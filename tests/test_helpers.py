import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / 'hpc-access/scripts/check_connection.sh'
TEMPLATE = ROOT / 'hpc-access/assets/slurm-job.sh'

class Helpers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.calls = self.path / 'calls'
        self.env = dict(os.environ, PATH=str(self.path)+os.pathsep+os.environ['PATH'], CALLS=str(self.calls))
        for cmd, status in [('ssh','SSH_STATUS'),('tailscale','NETWORK_STATUS')]:
            target=self.path/cmd
            target.write_text('#!/bin/bash\nprintf "%s\\n" "'+cmd+' $*" >> "$CALLS"\nexit "${'+status+':-0}"\n')
            target.chmod(0o755)
    def check(self, *args):
        return subprocess.run(['bash',str(HELPER),*args],env=self.env,capture_output=True,text=True)
    def test_vpn_uses_existing_ssh_without_tailscale(self):
        result=self.check('--ssh-alias','research-hpc','--network','vpn')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertNotIn('tailscale',self.calls.read_text())
        self.assertIn('StrictHostKeyChecking=yes',self.calls.read_text())
    def test_tailscale_failure_does_not_connect_or_fallback(self):
        self.env['NETWORK_STATUS']='1'
        self.assertEqual(self.check('--ssh-alias','research-hpc','--network','tailscale').returncode,3)
        self.assertNotIn('ssh',self.calls.read_text())
    def test_ssh_failure_is_reported(self):
        self.env['SSH_STATUS']='255'
        self.assertEqual(self.check('--ssh-alias','research-hpc','--network','direct').returncode,4)
    def test_arguments_cannot_be_ssh_options_or_commands(self):
        for alias in ('-oProxyCommand=bad','alias;bad','alias with space'):
            self.assertEqual(self.check('--ssh-alias',alias,'--network','vpn').returncode,2)
        self.assertFalse(self.calls.exists())
    def test_missing_and_unknown_arguments(self):
        self.assertEqual(self.check('--ssh-alias').returncode,2)
        self.assertEqual(self.check('--ssh-alias','valid','--network','automatic').returncode,2)
        self.assertFalse(self.calls.exists())
    def test_template_does_not_execute_a_workload(self):
        env=dict(self.env,SLURM_JOB_ID='123',RUN_DIR=str(self.path))
        result=subprocess.run(['bash',str(TEMPLATE)],env=env,capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('exit_code=2',(self.path/'run-exit.txt').read_text())
        original=(self.path/'run-start.txt').read_text()
        subprocess.run(['bash',str(TEMPLATE)],env=env,capture_output=True,text=True)
        self.assertEqual((self.path/'run-start.txt').read_text(),original)

    def test_pbs_jump_checks_transport_then_destination_scheduler(self):
        result=self.check('--ssh-alias','research-pbs','--network','tailscale',
                          '--scheduler','pbs','--jump-alias','research-jump','--queue','research')
        self.assertEqual(result.returncode,0,result.stderr)
        calls=self.calls.read_text().splitlines()
        self.assertEqual(len(calls),3)
        self.assertEqual(calls[0],'tailscale status')
        self.assertTrue(calls[1].endswith('research-jump true'))
        self.assertNotIn('sbatch',calls[1])
        self.assertIn('-J research-jump research-pbs',calls[2])
        self.assertIn('command -v qsub',calls[2])
        self.assertIn('command -v qstat',calls[2])
        self.assertIn("qstat -Q 'research'",calls[2])
        self.assertNotIn('sbatch',calls[2])
        self.assertIn('ForwardAgent=no',calls[2])
    def test_failed_jump_never_checks_destination(self):
        self.env['SSH_STATUS']='255'
        result=self.check('--ssh-alias','research-pbs','--network','direct',
                          '--scheduler','pbs','--jump-alias','research-jump')
        self.assertEqual(result.returncode,4)
        self.assertEqual(len(self.calls.read_text().splitlines()),1)
        self.assertNotIn('qsub',self.calls.read_text())
    def test_pbs_direct_does_not_require_jump_or_slurm(self):
        result=self.check('--ssh-alias','research-pbs-direct','--network','vpn','--scheduler','pbs')
        self.assertEqual(result.returncode,0,result.stderr)
        calls=self.calls.read_text()
        self.assertIn('qsub',calls)
        self.assertNotIn('sbatch',calls)
        self.assertNotIn(' -J ',calls)
        self.assertNotIn('tailscale',calls)
    def test_invalid_scheduler_queue_and_jump_rejected_before_ssh(self):
        for extra in [('--scheduler','unknown'),('--queue','queue'),
                      ('--scheduler','pbs','--queue',"x'; touch bad"),
                      ('--jump-alias','-oBad'),('--jump-alias','research-hpc'),
                      ('--jump-alias','')]:
            with self.subTest(extra=extra):
                self.assertEqual(self.check('--ssh-alias','research-hpc','--network','direct',*extra).returncode,2)
        self.assertFalse(self.calls.exists())
    def test_pbs_template_requires_allocation_and_preserves_run_record(self):
        template=ROOT/'hpc-access/assets/pbs-job.sh'
        env=dict(self.env,RUN_DIR=str(self.path))
        env.pop('PBS_JOBID',None)
        result=subprocess.run(['bash',str(template)],env=env,capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertFalse((self.path/'run-start.txt').exists())
        env['PBS_JOBID']='123.server'
        result=subprocess.run(['bash',str(template)],env=env,capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn('exit_code=2',(self.path/'run-exit.txt').read_text())
        original=(self.path/'run-start.txt').read_text()
        self.assertIn('job_id=123.server',original)
        subprocess.run(['bash',str(template)],env=env,capture_output=True,text=True)
        self.assertEqual((self.path/'run-start.txt').read_text(),original)

if __name__=='__main__': unittest.main()
