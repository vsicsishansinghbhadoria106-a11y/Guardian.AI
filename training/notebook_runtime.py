"""Shared subprocess bridge for Colab output and failure visibility."""
RUNNER = r"""import re
PY = BASE/'env/bin/python'
def run(*args):
    env = {k:v for k,v in os.environ.items() if k not in ('PYTHONPATH', 'PYTHONHOME')}
    # Colab may discard a child process's inherited stdout and stderr.
    with subprocess.Popen([str(a) for a in args], cwd=BASE, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding='utf8', errors='replace') as proc:
        try:
            for line in proc.stdout:
                print(re.sub(r'https?://\S+', '[URL hidden]', line), end='', flush=True)
            status = proc.wait()
        except BaseException:
            proc.kill()
            raise
    if status:
        raise RuntimeError(f'Process exited with status {status}. Check the output above before retrying.')
def script(source):
    run(PY, '-u', '-c', source)
"""
