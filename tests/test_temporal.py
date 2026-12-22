import uuid
from datetime import timedelta

from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker

from agent.temporal_wf import DurableAgentWorkflow, RunInput, apply_decision, run_until_pause


async def _run(env, tmp_path, signal, hours):
    async with Worker(
        env.client,
        task_queue="q",
        workflows=[DurableAgentWorkflow],
        activities=[run_until_pause, apply_decision],
    ):
        inp = RunInput("g", str(tmp_path / "s.db"), uuid.uuid4().hex, hours)
        h = await env.client.start_workflow(
            DurableAgentWorkflow.run, inp, id=uuid.uuid4().hex, task_queue="q"
        )
        await env.sleep(timedelta(days=3))  # the 3-day pause, instantly
        if signal is not None:
            await h.signal(DurableAgentWorkflow.decide, signal)
        return await h.result()


async def test_three_day_pause_then_approve(tmp_path):
    async with await WorkflowEnvironment.start_time_skipping() as env:
        assert await _run(env, tmp_path, True, hours=24 * 7) == "approved"


async def test_silence_fails_closed(tmp_path):
    async with await WorkflowEnvironment.start_time_skipping() as env:
        assert await _run(env, tmp_path, None, hours=48) == "rejected"
