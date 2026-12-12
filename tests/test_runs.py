import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "hpc-access"


class Runs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.env = dict(os.environ, HOME=str(self.root), PBS_JOBID="123.server", SLURM_JOB_ID="456",
                        PATH=str(self.root) + os.pathsep + os.environ["PATH"])
        conda = self.root / "miniconda3/etc/profile.d/conda.sh"
        conda.parent.mkdir(parents=True)
        conda.write_text("conda() { :; }\n")
        self.stub("nvidia-smi", "echo GPU")
        self.stub("qstat", "echo exec_vnode=test")
        (self.root / "scratch").mkdir()

    def stub(self, name, body):
        f = self.root / name
        f.write_text("#!/bin/bash\n" + body + "\n")
        f.chmod(0o700)

    def execute(self, *args):
        return subprocess.run(["bash", *args], env=self.env, text=True, capture_output=True)

    def test_submission_reservation(self):
        for backend in ("hpc", "cetus"):
            for mode in ("success", "ambiguous", "reject"):
                with self.subTest(backend=backend, mode=mode):
                    run = self.root / (backend + mode)
                    run.mkdir()
                    script = run / "job"
                    slurm = backend == "hpc"
                    script.write_text(("#SBATCH -p gpu" if slurm else "#PBS -q cyber") + "\ntrue\n")
                    job = "123" if slurm else "123.server"
                    response = dict(success="echo " + job, ambiguous="echo unknown", reject="exit 1")
                    self.stub("sbatch" if slurm else "qsub",
                              'echo call >> "$HOME/' + run.name + '/calls"\n' + response[mode])
                    args = (SKILL / "scripts/submit_once.sh", backend, run, script)
                    r = self.execute(*args)
                    self.assertEqual(r.returncode, 0 if mode == "success" else 4, r)
                    if mode == "success":
                        self.assertEqual((run / ".submission/job_id").read_text().strip(), job)
                    self.assertEqual(self.execute(*args).returncode, 3)
                    self.assertEqual((run / "calls").read_text(), "call\n")

    def test_stage_and_recovery(self):
        for template in ("cetus.pbs.in", "hpc.slurm.in"):
            pbs = template.startswith("cetus")
            cases = ["ok", "failed", "empty", "stale"] + (["noop", "mismatch", "direct", "copyfail"] if pbs else [])
            for case in cases:
                with self.subTest(template=template, case=case):
                    name = template + "-" + case
                    run = self.root / "runs" / name
                    staged = pbs and case != "direct"
                    dest = "$SCRATCH_DIR" if staged else "$RUN_DIR"
                    command = 'echo value > "' + dest + '/results/output"'
                    copy = 'cp "$SCRATCH_DIR/results/output" "$RUN_DIR/results/"' if staged else ":"
                    if case == "stale":
                        (run / "results").mkdir(parents=True)
                        (run / "results/output").write_text("old")
                    if case == "failed":
                        command = "false\ntrue"
                    if case == "empty":
                        command = command.replace("echo value", ":")
                    if case == "noop":
                        copy = ":"
                    if case == "mismatch":
                        copy = 'echo other > "$RUN_DIR/results/output"'
                    if case == "copyfail":
                        copy = "exit 7"
                    fields = dict(PROJECT_DIR=self.root, EXP_ID=name, CONDA_ENV="test", GPU_COUNT=1,
                                  CPU_COUNT=2, JOB_NAME="unit", MEMORY="8gb", TIME_LIMIT="00:01:00",
                                  CODE_REVISION="test", QOS="short", STAGE_IN_COMMAND=":",
                                  RUN_COMMAND=command, STAGE_OUT_COMMAND=copy,
                                  RESULT_MODE="staged" if staged else "direct", EXPECTED_RESULTS="output")
                    script = self.root / name
                    src = (SKILL / "assets" / template).read_text().replace("/scratch/", str(self.root) + "/scratch/")
                    script.write_text(re.sub(r"\{\{(\w+)\}\}", lambda m: str(fields[m[1]]), src))
                    r = self.execute(script)
                    ok = case in ("ok", "direct")
                    self.assertEqual(r.returncode == 0, ok, r)
                    m = next(run.glob("*.manifest")).read_text()
                    self.assertIn("exit_code=" + str(r.returncode), m)
                    if ok:
                        self.assertIn("last_phase=complete", m)
                        self.assertTrue(list(run.glob("*.sha256")))
                    if pbs and case != "stale":
                        scratch = Path(re.search("scratch=(.*)", m)[1])
                        self.assertEqual(scratch.exists(), not ok)
