# Muse Space integration

This specification describes an optional host interface. The repository supplies the advisor CLI. Muse provides storage, actions and the worker.

## Views

- **Council** — Show advisor availability, selected models, estimated cost and a draft editor. Let the user preview the public brief, select advisors, submit, cancel or retry a failed advisor. Display Markdown answers as they arrive, with elapsed time and a copy action. Sanitize rendered content.
- **History** — Search past questions in reverse chronological order. Expand the brief, individual answers and synthesis. Support follow-up, copying and confirmed deletion. Scope records to their owner.
- **Settings** — Configure roles, model choices, ordering, timeouts, fallback and answer length. Show private usage and health separately. Offer individual and bulk checks. Keep secrets in the vault and display only connection state.

## Worker contract

1. Poll `list_pending_questions`. Claim each item once with `mark_question_processing`. Read `get_config`, screen the brief and check consent before dispatch.
2. Call `set_advisor_progress` before each request. Persist each result through `save_advisor_answer` and count actual attempts with `record_usage`. Key writes by question, advisor and attempt to avoid duplicate results.
3. Check `get_question` before each call and write. On `cancel_question`, stop dispatch and discard late responses. Cancellation cannot recall a transmitted prompt.
4. Use `complete_question` for a synthesis with at least one answer. Mark partial results visibly. Use `fail_question` if all calls fail. Keep successful answers on `retry_advisor`. Screen each `follow_up` again. Prevent late writes after `delete_question`.
5. Apply settings with `save_config` or `reset_config`. Publish connection state via `update_advisor_status` and private health via `update_advisor_health`.

## Maintenance queue

Poll `list_pending_tasks` for `test_all_connections`, individual probes and `refresh_health`. Parse probe JSON even on exit 1. Save sanitized results with `save_test_result`. Restrict balance data to the owner.

For credential replacement, request a secure Muse form and deliver its short-lived link only to the owner via `set_key_capture_link`. Clear the link after use or expiry. Never log the URL or credential. Retest after replacement. Finish with `complete_task` or `cancel_task`.
