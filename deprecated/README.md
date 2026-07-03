# deprecated/ — quarantined one-off scripts

Quarantined 2026-07-03. Policy: **move, never delete** (owner rule V2). Every
file below was `git mv`-ed here with history intact and can be restored with
`git mv deprecated/<file> <file>`.

## How the list was derived

An AST-based import graph was built over every root-level `.py` file, rooted at
the real entry points: `app.py` (also the `vercel.json` build target),
`main.py`, `run.py`, `run_app.py`, `run_production.py`, `production.py`,
`api/index.py`, `app_routes.py`, `improved_routes.py`, `config.py`, `db_*.py`.
30 modules are reachable from those entry points; none of the files below are
imported, directly or transitively, by any of them. After the move,
`python -c "import app"` succeeds and the `tests/` suite still passes 48/48.

Kept at root despite being unreachable (operational/library value):
`init_db.py`, `upgrade_db.py`, `utils.py`, `port_manager.py`,
`security_framework.py`, `sector_regulatory_engine.py`,
`authentic_sector_insights.py`, `lifewise_insight_engine.py`, `deploy.py`,
`deploy_secure.py`, `start_asimov.py`.

## Quarantined files and reasons

### One-off bug-fix scripts (patched the DB/code in place, job done)
| File | Reason |
|---|---|
| fix_app_query.py | one-shot query patch |
| fix_audit_tool.py | one-shot repair script |
| fix_complete_audit_tool.py | one-shot repair script |
| fix_complete_system.py | one-shot repair script (contains a SyntaxError at line 172 — never importable) |
| fix_db_tables.py | one-shot DB repair |
| fix_framework_filter.py | one-shot filter patch |
| fix_framework_mapping.py | one-shot mapping patch |
| fix_insight_uniqueness_test.py | one-shot test patch |
| fix_query_references.py | one-shot query patch |
| fix_reports_database_schema.py | one-shot schema patch |
| fix_start_audit.py | one-shot route patch |
| fix_temporal_variation.py | one-shot patch |
| complete_bug_fix.py | one-shot repair script |

### One-off DB update / content-generation scripts
| File | Reason |
|---|---|
| update_all_lifewise_insights.py | one-shot content update |
| update_db_with_ai_insights.py | one-shot content update (calls OpenAI) |
| update_db_with_local_insights.py | one-shot content update |
| update_evidence_schema.py | one-shot schema migration (superseded by migrations.py) |
| update_framework_filter.py | one-shot patch |
| update_question_route.py | one-shot patch |
| update_with_custom_insights.py | one-shot content update |
| generate_enhanced_lifewise_insights.py | one-shot generator (calls OpenAI) |
| generate_lifewise_insights.py | one-shot generator |
| generate_lifewise_insights_with_ai.py | one-shot generator (calls OpenAI) |
| generate_real_world_insights.py | one-shot generator (calls OpenAI) |
| check_lifewise_insights.py | one-shot checker (calls OpenAI) |
| improve_lifewise_insights.py | one-shot content update |
| improved_lifewise_insights.py | superseded variant of enhanced_lifewise_insights.py |
| filter_by_sector.py | one-shot data filter |
| simplify_framework_filter.py | one-shot patch |
| functionality_overview.py | one-shot report generator |
| bulletproof_demo_integration.py | one-shot demo wiring |
| add_evidence_date_column.py | one-shot column migration (pattern now lives in migrations.py) |

### Live-server test scripts (not unit tests; need a running localhost:5000, bs4/selenium)
| File | Reason |
|---|---|
| test_all_functionality.py | live-server script (requests+bs4) |
| test_audit_navigation.py | live-server script |
| test_audits_page.py | live-server script |
| test_cases.py | live-server script |
| test_comprehensive_demo.py | live-server script |
| test_different_insight_generation.py | live-server script |
| test_evidence_features.py | live-server script |
| test_extensive_insights.py | live-server script |
| test_insight_customization.py | live-server script |
| test_insight_generation.py | live-server script |
| test_insight_generation_button.py | live-server script |
| test_insight_relevance.py | live-server script |
| test_insight_uniqueness.py | live-server script |
| test_lifewise_app.py | live-server script (also imports OpenAI at module level) |
| test_navigation.py | live-server script |
| test_problem_controls.py | live-server script |
| test_style_view.py | selenium browser script |
| test_suite.py | live-server script |
| test_temporal_variation.py | live-server script |

### One-off test harnesses / demo apps
| File | Reason |
|---|---|
| minimal_test_app.py | throwaway Flask app |
| simple_test_app.py | throwaway Flask app |
| quick_test.py | throwaway check |
| next_button_test.py | throwaway UI check |
| comprehensive_function_test.py | one-shot harness |
| comprehensive_integration_tests.py | one-shot harness |
| comprehensive_test_suite.py | one-shot harness |
| pre_release_test_suite.py | one-shot harness |
| demo1_validation_suite.py | one-shot harness |
| audit_ui_test_cases.py | manual UI checklist script |
| button_inventory.py | one-shot UI inventory |
| create_test_session.py | one-shot data seeder |

The real automated suite lives in `tests/` and runs with
`.venv/bin/python -m pytest tests/`.
