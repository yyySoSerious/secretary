import gradio as gr


THEME = gr.themes.Soft(
    primary_hue="green",
    neutral_hue="stone",
).set(
    body_background_fill="#f5f5f0",
    body_background_fill_dark="#f5f5f0",
    body_text_color="#202922",
    body_text_color_dark="#202922",
    background_fill_primary="#ffffff",
    background_fill_primary_dark="#ffffff",
    block_background_fill="#ffffff",
    block_background_fill_dark="#ffffff",
    input_background_fill="#f8f9f6",
    input_background_fill_dark="#f8f9f6",
    button_primary_background_fill="#214d3a",
    button_primary_background_fill_hover="#173d2d",
    button_primary_background_fill_dark="#214d3a",
    button_primary_background_fill_hover_dark="#173d2d",
)

CSS = """
footer { display: none !important; }
.gradio-container { max-width: 1440px !important; margin: auto !important; padding: 0 32px 48px !important; }
.app-header { display: flex; align-items: center; justify-content: space-between; gap: 20px; padding: 30px 0 26px; margin-bottom: 32px; border-bottom: 1px solid #dedfd8; }
.brand { margin: 0; color: #1d2921; font-weight: 750; letter-spacing: -.055em; font-size: 28px; line-height: 42px; }
.brand-initial { color: #477a58; }
.brand-dot { color: #83a88a; }
.header-ornament { display: flex; align-items: center; gap: 5px; }
.header-ornament span { display: block; width: 5px; height: 5px; border-radius: 50%; background: #b6c5b7; }
.header-ornament span:first-child { width: 30px; border-radius: 4px; background: #6d9477; }
.header-ornament span:last-child { background: #dce5da; }
.workspace { gap: 20px !important; align-items: stretch !important; }
.panel { background: #fff !important; border: 1px solid #e6e9e3 !important; border-radius: 18px !important; padding: 25px !important; box-shadow: 0 4px 20px rgba(32, 46, 34, .035); }
.panel-heading { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; margin-bottom: 10px; }
.panel-heading h2 { margin: 0 0 5px; font-size: 17px; color: #203027; letter-spacing: -.025em; }
.panel-heading p { margin: 0; font-size: 12px; line-height: 1.5; color: #8b948b; }
.panel-index { font-size: 11px; color: #a9b3a9; font-weight: 700; letter-spacing: .08em; }
.form-panel label span { font-size: 12px !important; color: #3a493e !important; font-weight: 700 !important; background: transparent !important; border: 0 !important; box-shadow: none !important; }
.form-panel textarea { border: 1px solid #e8ebe5 !important; border-radius: 11px !important; background: #f8f9f6 !important; padding: 13px !important; color: #26342a !important; line-height: 1.55 !important; box-shadow: none !important; }
.form-panel textarea:focus { border-color: #70947a !important; }
.form-panel textarea::placeholder { color: #abb2aa !important; }
#run-button { border: 0 !important; border-radius: 10px !important; min-height: 48px; font-weight: 700; box-shadow: none !important; }
#approve-button { border-radius: 10px !important; min-height: 44px; }
.helper { color: #9aa39a; font-size: 11px; line-height: 1.6; margin: 0; }
.live-pill { display: inline-flex; gap: 7px; align-items: center; white-space: nowrap; background: #f1f5ef; color: #67826d; border-radius: 20px; padding: 6px 9px; font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; }
.live-dot { height: 6px; width: 6px; border-radius: 50%; background: #83a88a; }
.status { display: flex; align-items: center; gap: 8px; padding: 13px 14px; border: 1px solid #e9eee7; border-radius: 10px; background: #f8faf7; color: #627568; font-size: 12px; font-weight: 600; }
.status-dot { width: 7px; height: 7px; background: #8cac90; border-radius: 50%; flex: none; }
.status.waiting { background: #fff9ee; border-color: #f1e7d0; color: #8d6a32; }
.status.waiting .status-dot { background: #d3a54c; }
.status.error { background: #fff6f4; border-color: #f2dfda; color: #a3584c; }
.status.error .status-dot { background: #c97769; }
.todo-summary { display: flex; justify-content: space-between; align-items: center; color: #89948b; font-size: 11px; font-weight: 700; margin: 12px 0 3px; }
.todo-list { list-style: none; margin: 0; padding: 0; }
.todo-item { display: flex; align-items: flex-start; gap: 11px; padding: 13px 0; border-bottom: 1px solid #f0f2ed; }
.todo-item:last-child { border-bottom: 0; }
.todo-icon { flex: none; display: grid; place-items: center; width: 19px; height: 19px; border: 1.5px solid #ced8ce; border-radius: 50%; color: #fff; font-size: 11px; line-height: 1; }
.todo-item.completed .todo-icon { border-color: #6b9674; background: #6b9674; }
.todo-item.in_progress .todo-icon { border: 5px solid #d5e8d5; background: #5e8e69; }
.todo-content { min-width: 0; color: #344339; font-size: 13px; line-height: 1.45; overflow-wrap: anywhere; }
.todo-item.completed .todo-content { color: #9aa59b; text-decoration: line-through; }
.todo-state { display: block; margin-top: 3px; color: #9ca89d; font-size: 10px; font-weight: 700; letter-spacing: .05em; text-transform: uppercase; }
.todo-empty { padding: 35px 14px; text-align: center; border: 1px dashed #e2e8df; border-radius: 12px; margin-top: 12px; color: #96a196; font-size: 12px; line-height: 1.6; }
.todo-empty-icon { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 11px; margin: 0 auto 10px; background: #f1f5ef; color: #85a38a; font-size: 18px; }
.conversation-panel { margin-top: 20px; }
#conversation { border: 0 !important; background: #fafbf9 !important; border-radius: 12px !important; }
@media (max-width: 700px) {
  .gradio-container { padding: 0 16px 32px !important; }
  .app-header { margin-bottom: 24px; }
  .panel { padding: 20px !important; }
}
"""
