import asyncio
import logging
from html import escape

import gradio as gr

from manager import Manager
from styles import CSS, THEME


logger = logging.getLogger(__name__)


def render_status(text: str, kind: str = "") -> str:
    """Render an HTML status indicator with the given text and styling.

    Args:
        text: Status message to display.
        kind: Optional CSS class for the status type.

    Returns:
        HTML string representing the status indicator.
    """
    return (
        f'<div class="status {escape(kind)}" role="status">'
        f'<span class="status-dot"></span>{escape(text)}</div>'
    )


def render_todos(todos: list[dict]) -> str:
    """Render the agent's task plan as an HTML todo list.

    Displays each task with its current status and a completion summary.
    Returns a placeholder message when no tasks are available.

    Args:
        todos: List of todo items containing their content and status.

    Returns:
        HTML string representing the task plan.
    """
    if not todos:
        return (
            '<div class="todo-empty"><span class="todo-empty-icon">✓</span>'
            "Your plan will appear here as the agent works.</div>"
        )

    labels = {"pending": "To do", "in_progress": "In progress", "completed": "Done"}
    completed = sum(todo.get("status") == "completed" for todo in todos)
    items = []
    for todo in todos:
        state = todo.get("status", "pending")
        if state not in labels:
            state = "pending"
        icon = "✓" if state == "completed" else ""
        content = escape(str(todo.get("content", "")))
        items.append(
            f'<li class="todo-item {state}"><span class="todo-icon">{icon}</span>'
            f'<span class="todo-content">{content}'
            f'<span class="todo-state">{labels[state]}</span></span></li>'
        )
    return (
        f'<div class="todo-summary"><span>THE PLAN</span>'
        f"<span>{completed} / {len(todos)} DONE</span></div>"
        f'<ul class="todo-list">{"".join(items)}</ul>'
    )


def cleanup_manager(manager: Manager | None) -> None:
    if manager is not None:
        manager.cleanup()


async def run_workflow(message: str, criteria: str, history: list[dict], manager: Manager | None, *,
    resume: bool = False,
):
    """Execute or resume an agent workflow and stream UI updates.

    Initializes the manager when necessary, executes the agent workflow,
    and periodically yields updates to the interface, including conversation
    history, task progress, and execution status. Handles approval interruptions
    and cleans up resources when execution fails or is cancelled.

    Args:
        message: User's task or request.
        criteria: Conditions defining a successful result.
        history: Existing conversation history.
        manager: Manager instance associated with the workflow.
        resume: Whether to resume a paused workflow instead of starting a new one.

    Yields:
        Tuples containing the manager, updated conversation history,
        rendered task plan and status, and updated button states.
    """
    history = list(history or [])
    if resume:
        if manager is None or not manager.paused:
            raise gr.Error("There is no action waiting for approval.")
        display_history = history
    else:
        message = (message or "").strip()
        if not message:
            raise gr.Error("Enter a task before starting.")
        if manager is not None and manager.paused:
            raise gr.Error("Approve the pending action before starting another task.")
        display_history = history + [{"role": "user", "content": message}]
        if manager is None:
            manager = Manager()

    yield (
        manager, display_history, render_todos(manager.todos),
        render_status("Preparing your workspace" if not resume else "Resuming work"),
        gr.update(interactive=False), gr.update(visible=False),
    )

    async def execute():
        if manager.worker is None:
            await manager.setup()
        if resume:
            return await manager.resume(history)
        return await manager.run_turn(message, criteria or "", history)

    task = asyncio.create_task(execute())
    finished = False
    try:
        previous_todos = None
        while not task.done():
            done, _ = await asyncio.wait({task}, timeout=0.25)
            current_todos = render_todos(manager.todos)
            if not done and current_todos != previous_todos:
                previous_todos = current_todos
                yield (
                    manager, display_history, current_todos,
                    render_status("Working on your task"),
                    gr.update(interactive=False), gr.update(visible=False),
                )

        updated_history = await task
        finished = True
        if manager.paused:
            status = render_status("Your input is needed to continue", "waiting")
        else:
            status = render_status("Run finished")
        yield (
            manager, updated_history, render_todos(manager.todos), status,
            gr.update(interactive=not manager.paused),
            gr.update(visible=manager.paused, interactive=True),
        )
    except Exception:
        logger.exception("The task could not be completed")
        cleanup_manager(manager)
        finished = True
        yield (
            None,
            display_history + [{
                "role": "assistant",
                "content": "The run failed. Check the server logs for details, then try again.",
            }],
            render_todos(manager.todos),
            render_status("Something went wrong", "error"),
            gr.update(interactive=True), gr.update(visible=False),
        )
    finally:
        if not finished:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            cleanup_manager(manager)


async def start_task(message, criteria, history, manager):
    """Start a new agent workflow and stream its UI updates.

    Delegates execution to run_workflow and forwards its yielded updates.

    Args:
        message: User's task or request.
        criteria: Conditions defining a successful result.
        history: Existing conversation history.
        manager: Manager instance associated with the current session.

    Yields:
        UI updates produced during workflow execution.
    """
    async for update in run_workflow(message, criteria, history, manager):
        yield update


async def approve_task(history, manager):
    """Approve pending actions and resume the agent workflow.

    Delegates execution to run_workflow in resume mode and forwards
    its yielded updates.

    Args:
        history: Existing conversation history.
        manager: Manager instance containing the paused workflow.

    Yields:
        UI updates produced while the workflow resumes.
    """
    async for update in run_workflow("", "", history, manager, resume=True):
        yield update


def create_app() -> gr.Blocks:
    with gr.Blocks(title="Secretary") as app:
        manager = gr.State(value=None, delete_callback=cleanup_manager)
        gr.HTML(
            '<header class="app-header">'
            '<h1 class="brand"><span class="brand-initial">Secr</span>etary<span class="brand-dot" aria-hidden="true">.</span></h1>'
            '<div class="header-ornament" aria-hidden="true"><span></span><span></span><span></span></div>'
            '</header>'
        )
        with gr.Row(elem_classes="workspace"):
            with gr.Column(scale=5, min_width=320, elem_classes=["panel", "form-panel"]):
                gr.HTML(
                    '<div class="panel-heading"><div><h2>Start with a task</h2>'
                    "<p>Tell your assistant what you need done.</p></div>"
                    '<span class="panel-index">01 / BRIEF</span></div>'
                )
                task_input = gr.Textbox(
                    label="Your task",
                    placeholder="e.g. Research a few options for my next trip and put together an itinerary.",
                    lines=5,
                )
                criteria_input = gr.Textbox(
                    label="Success criteria",
                    placeholder="What does a great result look like? Include any details or constraints.",
                    lines=4,
                )
                run_button = gr.Button("Start task  →", variant="primary", elem_id="run-button")
                gr.HTML('<p class="helper">Your assistant may pause to ask for your approval or help.</p>')
                approve_button = gr.Button(
                    "Approve & continue  →", visible=False, elem_id="approve-button"
                )
            with gr.Column(scale=4, min_width=320, elem_classes="panel"):
                gr.HTML(
                    '<div class="panel-heading"><div><h2>Task plan</h2>'
                    "<p>A little progress, one step at a time.</p></div>"
                    '<span class="live-pill"><span class="live-dot"></span> Live</span></div>'
                )
                status = gr.HTML(render_status("Ready when you are"))
                todos = gr.HTML(render_todos([]))
        with gr.Column(elem_classes=["panel", "conversation-panel"]):
            gr.HTML(
                '<div class="panel-heading"><div><h2>Conversation</h2>'
                "<p>Updates, requests and the final result live here.</p></div>"
                '<span class="panel-index">02 / ACTIVITY</span></div>'
            )
            conversation = gr.Chatbot(
                label="Conversation", show_label=False, elem_id="conversation",
                height=300, placeholder="Your conversation will appear here.",
                buttons=["copy"], feedback_options=None,
            )
        outputs = [manager, conversation, todos, status, run_button, approve_button]
        run_button.click(
            start_task, [task_input, criteria_input, conversation, manager], outputs,
            show_progress="hidden",
        )
        approve_button.click(
            approve_task, [conversation, manager], outputs, show_progress="hidden",
        )
    return app.queue(default_concurrency_limit=None)


def main():
    create_app().launch(theme=THEME, css=CSS)


if __name__ == "__main__":
    main()