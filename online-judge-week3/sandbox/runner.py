
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import limits


def apply_resource_limits():
    """Apply Linux process resource limits."""
    import resource

    resource.setrlimit(
        resource.RLIMIT_CPU,
        (limits.CPU_TIME_LIMIT, limits.CPU_TIME_LIMIT + 1)
    )

    memory_bytes = limits.MEMORY_LIMIT_MB * 1024 * 1024
    resource.setrlimit(
        resource.RLIMIT_AS,
        (memory_bytes, memory_bytes)
    )

    output_bytes = limits.MAX_OUTPUT_SIZE
    resource.setrlimit(
        resource.RLIMIT_FSIZE,
        (output_bytes, output_bytes)
    )

    resource.setrlimit(
        resource.RLIMIT_NPROC,
        (limits.MAX_PROCESSES, limits.MAX_PROCESSES)
    )

    resource.setrlimit(
        resource.RLIMIT_CORE,
        (0, 0)
    )


def read_limited_file(path, max_size):
    with open(path, "rb") as file:
        data = file.read(max_size + 1)

    truncated = len(data) > max_size

    return (
        data[:max_size].decode("utf-8", errors="replace"),
        truncated
    )


def execute_submission(request):
    language = request.get("language")
    source = request.get("source")
    stdin_data = request.get("stdin", "")

    # Validate language
    if language not in limits.SUPPORTED_LANGUAGES:
        return {
            "status": "ERROR",
            "message": "Unsupported language"
        }

    # Validate source code
    if not isinstance(source, str) or not source.strip():
        return {
            "status": "ERROR",
            "message": "Source code is empty or invalid"
        }

    # Validate input
    if not isinstance(stdin_data, str):
        return {
            "status": "ERROR",
            "message": "Input must be a string"
        }

    source_bytes = source.encode("utf-8")

    if len(source_bytes) > limits.MAX_SOURCE_SIZE:
        return {
            "status": "ERROR",
            "message": "Source code exceeds size limit"
        }

    with tempfile.TemporaryDirectory(prefix="oj-") as temp:
        workdir = Path(temp)

        source_path = workdir / (
            "main" + limits.SUPPORTED_LANGUAGES[language]
        )

        stdout_path = workdir / "stdout.txt"
        stderr_path = workdir / "stderr.txt"
        stdin_path = workdir / "stdin.txt"

        source_path.write_bytes(source_bytes)
        stdin_path.write_text(stdin_data, encoding="utf-8")

        # Python execution
        if language == "python":
            command = [
                sys.executable,
                "-I",
                "-B",
                str(source_path)
            ]

        # C++ compilation
        else:
            binary_path = workdir / "program"

            compile_command = [
                "g++",
                "-std=c++17",
                "-O2",
                "-pipe",
                str(source_path),
                "-o",
                str(binary_path)
            ]

            try:
                with open(stdout_path, "wb") as out_file, \
                     open(stderr_path, "wb") as err_file:

                    process = subprocess.Popen(
                        compile_command,
                        stdin=subprocess.DEVNULL,
                        stdout=out_file,
                        stderr=err_file,
                        shell=False,
                        start_new_session=True,
                        preexec_fn=apply_resource_limits
                    )

                    try:
                        code = process.wait(
                            timeout=limits.WALL_TIME_LIMIT
                        )
                        compile_timed_out = False

                    except subprocess.TimeoutExpired:
                        compile_timed_out = True

                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass

                        process.wait()

            except Exception as error:
                return {
                    "status": "ERROR",
                    "message": "Compilation process could not start",
                    "details": repr(error)
                }

            if compile_timed_out:
                return {
                    "status": "COMPILE_TIMEOUT",
                    "message": "Compilation exceeded time limit"
                }

            if code != 0:
                error_output, truncated = read_limited_file(
                    stderr_path,
                    limits.MAX_OUTPUT_SIZE
                )

                return {
                    "status": "COMPILE_ERROR",
                    "exit_code": code,
                    "stderr": error_output,
                    "output_truncated": truncated
                }

            command = [str(binary_path)]

        # Execute program
        try:
            with open(stdin_path, "rb") as input_file, \
                 open(stdout_path, "wb") as out_file, \
                 open(stderr_path, "wb") as err_file:

                start = time.monotonic()

                process = subprocess.Popen(
                    command,
                    stdin=input_file,
                    stdout=out_file,
                    stderr=err_file,
                    shell=False,
                    start_new_session=True,
                    preexec_fn=apply_resource_limits
                )

                try:
                    return_code = process.wait(
                        timeout=limits.WALL_TIME_LIMIT
                    )
                    timed_out = False

                except subprocess.TimeoutExpired:
                    timed_out = True

                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass

                    process.wait()

                elapsed = time.monotonic() - start

        except Exception as error:
            return {
                "status": "ERROR",
                "message": "Execution process could not start",
                "details": repr(error)
            }

        # Read execution output
        stdout, stdout_truncated = read_limited_file(
            stdout_path,
            limits.MAX_OUTPUT_SIZE
        )

        stderr, stderr_truncated = read_limited_file(
            stderr_path,
            limits.MAX_OUTPUT_SIZE
        )

        # Check output limit
        output_limit_exceeded = (
            return_code == -signal.SIGXFSZ
            or "File too large" in stderr
            or "Errno 27" in stderr
        )

        # Check memory allocation errors
        memory_limit_exceeded = (
            "MemoryError" in stderr
            or "std::bad_alloc" in stderr
            or "Cannot allocate memory" in stderr
            or "cannot allocate memory" in stderr
        )

        # Determine execution status
        if output_limit_exceeded:
            status = "OUTPUT_LIMIT_EXCEEDED"

        elif timed_out or return_code == -signal.SIGXCPU:
            status = "TIME_LIMIT_EXCEEDED"

        elif memory_limit_exceeded:
            status = "MEMORY_LIMIT_EXCEEDED"

        elif return_code == 0:
            status = "ACCEPTED"

        else:
            status = "RUNTIME_ERROR"

        return {
            "status": status,
            "exit_code": return_code,
            "execution_time_seconds": round(elapsed, 4),
            "stdout": stdout,
            "stderr": stderr,
            "output_truncated": (
                output_limit_exceeded
                or stdout_truncated
                or stderr_truncated
            )
        }


def main():
    try:
        request = json.load(sys.stdin)
        result = execute_submission(request)

    except json.JSONDecodeError:
        result = {
            "status": "ERROR",
            "message": "Invalid JSON input"
        }

    except Exception as error:
        print(
            f"Internal runner error: {error}",
            file=sys.stderr
        )

        result = {
            "status": "ERROR",
            "message": "Internal runner error",
            "details": repr(error)
        }

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
