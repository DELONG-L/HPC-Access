# PBS execution and records

Use these commands for a verified PBS Pro/OpenPBS-style destination, including installations such as CETUS. Obtain queue names, resource syntax, account requirements, and permissions from that installation; verify the group defaults against live policy.

## Prepare and submit

Read the project's protocol and inspect current state with `qstat -Q` and, for the selected queue, `qstat -Qf QUEUE`. Queue visibility alone does not establish submission entitlement. Check filesystem permissions independently of queue ACLs. Use a confirmed writable project or home directory for durable outputs.

For the group template use [run lifecycle](run-lifecycle.md). For a custom cluster copy `assets/pbs-job.sh` into a fresh run directory and replace its guard with the project environment and command. Set an absolute existing `RUN_DIR` within the reviewed script or export that specific value through the site's supported submission options. Set the working directory explicitly; do not assume the job starts in the submission directory. Create output/log directories before submission.

Choose the queue, CPU count, memory, GPU count, wall time, and stdout/stderr paths from live site policy. Record the exact `qsub` command and its returned job ID. Do not submit until the user's task authorizes execution. Run GPU and long CPU work through PBS, including diagnostics that use compute resources.

Node-local scratch is temporary and site-specific. Stage inputs into a job-specific directory only within the allocation, copy durable results back, and verify stage-out before deleting that job's scratch. Do not presume that the jump host and compute cluster share storage or environments.

## Monitor and interpret

- `qstat -u "$USER"`: inspect the user's current jobs.
- `qstat -f JOB_ID`: inspect the selected job and recorded allocation.
- `qstat -fx JOB_ID`: inspect historical details when supported and retained by the site.
- `qdel JOB_ID`: cancel the specifically authorized job after checking identity and ownership.

Keep the server suffix in a returned PBS job ID. Combine scheduler state, `Exit_status`, application logs, and expected outputs before reporting completion. A disappeared job is not proof of success; history can be unavailable or expire. Retain failed-run evidence.

The resource request and recorded allocation determine GPU usage. Record `exec_vnode`, `CUDA_VISIBLE_DEVICES`, `PBS_GPUFILE`, and device information inside the allocation when relevant. More visible devices or an unset binding variable do not increase the allocation and do not alone invalidate it. Configure the application to use no more GPUs than allocated.

Record backend/alias, scheduler, job ID, source revision, parameters, input/environment versions, logs, and output locations. Retrieve the agreed results with the destination SSH alias; the jump host only forwards the connection. Validate scientific results separately from scheduler completion.
