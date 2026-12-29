"""Reproducible local engineering measurements over the public synthetic prompts."""
import json
from math import ceil
from pathlib import Path
from platform import python_version
from random import Random
from statistics import median
import sys
from time import perf_counter_ns

import psutil


def main():
    process = psutil.Process()
    baseline = process.memory_info().rss
    start = perf_counter_ns()
    from guardian_assistant import offline_chat_reply
    first = offline_chat_reply("How long should I brush my teeth?")
    startup = (perf_counter_ns()-start)/1e6
    if "two minutes" not in first:
        raise RuntimeError("Unexpected initial answer")
    imported = process.memory_info().rss
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root/"tests"))
    from test_chat_cases import challenges
    rows = list(challenges())
    rng = Random(2026)
    samples = []
    peak = process.memory_info().rss
    for _ in range(5):
        rng.shuffle(rows)
        for lang, question, key, expected in rows:
            before = perf_counter_ns()
            actual = offline_chat_reply(question)
            samples.append((perf_counter_ns()-before)/1e6)
            if actual != expected:
                raise RuntimeError(f"Unexpected answer in {lang} for {key}")
            if len(samples)%100 == 0:
                peak = max(peak, process.memory_info().rss)
    print(json.dumps(dict(python=python_version(), prompts=len(rows), calls=len(samples),
                          import_first_ms=round(startup,3),
                          median_ms=round(median(samples),4),
                          p95_ms=round(sorted(samples)[ceil(len(samples)*.95)-1],4),
                          import_delta_mib=round((imported-baseline)/2**20,2),
                          sampled_delta_with_fixtures_mib=round((peak-baseline)/2**20,2),
                          sampled_process_mib=round(peak/2**20,2)),indent=2))


if __name__ == "__main__":
    main()
