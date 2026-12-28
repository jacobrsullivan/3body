import sys, pathlib, tempfile
sys.dont_write_bytecode = True
ROOT = pathlib.Path("/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1")
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments/110_round3_test"), str(pathlib.Path(__file__).parent)]
if __name__ == "__main__":
    from rfi import jobs
    import made_up_worker_check as M, r3_run as RUN, r3_lib as RL
    for n, at, w in ((12, 0, 2), (200, 0, 4), (200, 150, 4), (1000, 3, 8)):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "r.jsonl"
            todo = [{"id": f"j{i:04d}", "ends_its_process": i == at} for i in range(n)]
            info = jobs.run(M.work, todo, path, workers=w)
            again = jobs.run(M.work, todo, path, workers=w)
            lost = set(again["failed_ids"])
            import time; t = time.time()
            still = RUN.run_lost_jobs_apart(M.work, [j for j in todo if j["id"] in lost], path, w)
            print(f"jobs {n}, the job that ends its process at {at}, workers {w}: lost after start 1: {len(info['failed_ids'])}; after start 2: {len(lost)}; "
                  f"after run_lost_jobs_apart: {still}, records {len(RL.read_jsonl(path))}, {time.time()-t:.1f} s")
