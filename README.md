# AI 서비스 관측성, SRE 및 AIOps 운영 자동화 (VOL.4) — 실습 소스코드

이 압축 파일은 교재에 수록된 소스코드를 교재와 동일한 경로로 담고 있습니다.

## 실행 환경

- 운영체제: 윈도우 10 / 윈도우 11
- 편집기: Visual Studio Code
- 파이썬: 3.13.x

## 사용 방법

1. 압축을 풀어 원하는 폴더(예: `D:\ai_infra`)에 둡니다.
2. VS Code에서 `파일 > 폴더 열기`로 그 폴더를 엽니다.
3. 교재에 적힌 터미널 명령을 그대로 입력해 실행합니다.

## 수록 파일 목록

| 경로 | 줄 수 |
|---|---|
| `ch01/02_metrics/metric_types.py` | 73 |
| `ch01/03_core/percentile.py` | 49 |
| `ch01/03_core/error_rate.py` | 61 |
| `ch01/03_core/availability.py` | 48 |
| `ch01/04_model/gpu_report.py` | 54 |
| `ch01/04_model/token_metrics.py` | 53 |
| `ch01/05_design/retention_calc.py` | 51 |
| `ch02/01_prometheus/compose.yaml` | 7 |
| `ch02/01_prometheus/prometheus.yml` | 24 |
| `ch02/01_prometheus/compose.yaml` | 36 |
| `ch02/01_prometheus/prometheus.yml` | 10 |
| `ch02/01_prometheus/targets/nodes.json` | 9 |
| `ch02/01_prometheus/prometheus.yml` | 7 |
| `ch02/01_prometheus/compose.yaml` | 11 |
| `ch02/02_ai_api/app/metrics.py` | 30 |
| `ch02/02_ai_api/app/main.py` | 50 |
| `ch02/02_ai_api/app/main.py` | 27 |
| `ch02/02_ai_api/Dockerfile` | 16 |
| `ch02/02_ai_api/requirements.txt` | 3 |
| `ch02/01_prometheus/compose.yaml` | 13 |
| `ch02/01_prometheus/prometheus.yml` | 9 |
| `ch02/01_prometheus/compose.gpu.yaml` | 18 |
| `ch02/02_ai_api/app/metrics.py` | 22 |
| `ch03/01_setup/compose.yaml` | 43 |
| `ch03/01_setup/prometheus/prometheus.yml` | 16 |
| `ch03/01_setup/first_query.promql` | 5 |
| `ch03/02_provisioning/grafana/provisioning/datasources/prometheus.yaml` | 19 |
| `ch03/02_provisioning/grafana/provisioning/dashboards/dashboards.yaml` | 15 |
| `ch03/02_provisioning/grafana/dashboards/ai-node-basic.json` | 26 |
| `ch03/03_node/queries_cpu.promql` | 13 |
| `ch03/03_node/queries_memory.promql` | 9 |
| `ch03/03_node/queries_disk.promql` | 15 |
| `ch03/03_node/queries_network.promql` | 12 |
| `ch03/03_node/queries_overview.promql` | 13 |
| `ch03/04_serving/serving/app.py` | 58 |
| `ch03/04_serving/serving/Dockerfile` | 9 |
| `ch03/04_serving/compose.serving.yaml` | 23 |
| `ch03/04_serving/prometheus/job_serving.yml` | 9 |
| `ch03/04_serving/queries_traffic.promql` | 14 |
| `ch03/04_serving/queries_latency.promql` | 12 |
| `ch03/04_serving/queries_errors.promql` | 10 |
| `ch03/04_serving/queries_gpu.promql` | 14 |
| `ch03/04_serving/queries_llm.promql` | 12 |
| `ch03/05_alerting/grafana/provisioning/alerting/rules.yaml` | 48 |
| `ch03/05_alerting/grafana/provisioning/alerting/policies.yaml` | 22 |
| `ch03/05_alerting/grafana/provisioning/alerting/mute_timings.yaml` | 16 |
| `ch03/05_alerting/grafana-smtp.env` | 11 |
| `ch03/05_alerting/grafana/provisioning/alerting/contactpoints.yaml` | 21 |
| `ch03/05_alerting/webhook_sample.json` | 17 |
| `ch03/05_alerting/alert-hook/hook.py` | 42 |
| `ch03/05_alerting/compose.alerting.yaml` | 23 |
| `ch04/02_loki/compose.yaml` | 46 |
| `ch04/02_loki/loki-config.yaml` | 31 |
| `ch04/02_loki/config.alloy` | 56 |
| `ch04/02_loki/logql_cheatsheet.txt` | 26 |
| `ch04/03_analysis/make_sample_logs.py` | 63 |
| `ch04/03_analysis/analyze_access.py` | 42 |
| `ch04/03_analysis/analyze_infer.py` | 36 |
| `ch04/03_analysis/gpu_scan.py` | 38 |
| `ch04/03_analysis/root_cause.py` | 44 |
| `ch04/04_trace/trace_model.py` | 49 |
| `ch04/04_trace/propagate.py` | 33 |
| `ch04/04_trace/waterfall.py` | 39 |
| `ch04/05_otel/requirements.txt` | 13 |
| `ch04/05_otel/app.py` | 62 |
| `ch04/05_otel/client.py` | 25 |
| `ch04/05_otel/trace_report.py` | 54 |
| `ch05/02_slo/slo_table.py` | 44 |
| `ch05/02_slo/error_budget.py` | 81 |
| `ch05/03_metrics/availability.py` | 54 |
| `ch05/03_metrics/latency_stat.py` | 59 |
| `ch05/04_incident/severity.py` | 69 |
| `ch05/04_incident/report_template.txt` | 6 |
| `ch05/05_auto/checklist.py` | 94 |
| `ch05/05_auto/crontab_example.txt` | 4 |
| `ch05/05_auto/mock_api.py` | 35 |
| `ch05/05_auto/health_check.py` | 90 |
| `ch05/05_auto/mock_hook.py` | 34 |
| `ch05/05_auto/notifier.py` | 87 |
| `ch05/05_auto/incident_db.py` | 104 |
| `ch05/05_auto/ops_report.py` | 96 |
| `ch06/01_intro/env_check.py` | 39 |
| `ch06/02_data/make_metrics.py` | 28 |
| `ch06/02_data/make_log.py` | 27 |
| `ch06/02_data/log_analyze.py` | 28 |
| `ch06/02_data/metric_stats.py` | 29 |
| `ch06/02_data/preprocess.py` | 35 |
| `ch06/02_data/plot_metrics.py` | 35 |
| `ch06/03_rule/t_static.py` | 32 |
| `ch06/03_rule/t_moving.py` | 26 |
| `ch06/03_rule/t_sigma.py` | 35 |
| `ch06/03_rule/t_zscore.py` | 38 |
| `ch06/03_rule/t_combine.py` | 45 |
| `ch06/04_ml/ml_iforest.py` | 47 |
| `ch06/04_ml/ml_ocsvm.py` | 32 |
| `ch06/04_ml/ml_autoencoder.py` | 55 |
| `ch06/04_ml/ml_evaluate.py` | 37 |
| `ch06/05_aiops/event_collect.py` | 56 |
| `ch06/05_aiops/event_classify.py` | 41 |
| `ch06/05_aiops/notifier.py` | 50 |
| `ch06/05_aiops/recovery.py` | 60 |
| `ch06/05_aiops/recovery_log.py` | 55 |
| `ch06/05_aiops/aiops_run.py` | 51 |
