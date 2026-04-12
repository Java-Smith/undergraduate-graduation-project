from pathlib import Path
path = Path(r'e:\cursor\workspace_test\src\views\FundPkRoomPage.vue')
text = path.read_text(encoding='utf-8')
replacements = [
('''.pk-control-vs { width: 76px; height: 76px; border-radius: 50%; display: grid; place-items: center; font-size: 24px; font-weight: 800; color: #f8fbff; background: radial-gradient(circle at 30% 30%, rgba(59,130,246,.95), rgba(79,70,229,.58) 45%, rgba(249,115,22,.55) 100%); box-shadow: 0 0 0 10px rgba(37,99,235,.08), 0 18px 34px rgba(37,99,235,.22); }
.pk-control-copy { margin: 0; max-width: 240px; font-size: 12px; line-height: 1.75; color: #9fb0d4; }
''','''.pk-control-vs { width: 76px; height: 76px; border-radius: 50%; display: grid; place-items: center; font-size: 24px; font-weight: 800; color: #f8fbff; background: radial-gradient(circle at 30% 30%, rgba(59,130,246,.95), rgba(79,70,229,.58) 45%, rgba(249,115,22,.55) 100%); box-shadow: 0 0 0 10px rgba(37,99,235,.08), 0 18px 34px rgba(37,99,235,.22); animation: pkVsPulse 3.6s ease-in-out infinite; }
.pk-control-copy { margin: 0; max-width: 240px; font-size: 12px; line-height: 1.75; color: #9fb0d4; }
.pk-control-tower::after { content: ''; position: absolute; inset: 14px; border-radius: 18px; border: 1px solid rgba(125,211,252,.08); box-shadow: inset 0 0 40px rgba(59,130,246,.08); pointer-events: none; }
'''),
('''.pk-card-skeleton :deep(.el-skeleton),
.pk-card-skeleton :deep(.el-skeleton__paragraph),
.pk-card-skeleton :deep(.el-skeleton__item) {
  height: 100%;
  box-sizing: border-box;
}

.pk-descriptions {
  --el-fill-color-blank: rgba(15, 23, 42, 0.92);
  --el-fill-color-light: rgba(15, 23, 42, 0.92);
  --el-border-color-lighter: rgba(51, 65, 85, 0.85);
  --el-text-color-primary: #e5edff;
  --el-text-color-regular: #9ca3af;
}

.pk-descriptions :deep(.el-descriptions__body),
.pk-descriptions :deep(.el-descriptions__cell),
.pk-descriptions :deep(.el-descriptions__label),
.pk-descriptions :deep(.el-descriptions__content) {
  background-color: transparent !important;
}

.pk-side-card-a .pk-descriptions :deep(.el-descriptions__cell) {
  border-color: rgba(59, 130, 246, 0.22) !important;
}

.pk-side-card-b .pk-descriptions :deep(.el-descriptions__cell) {
  border-color: rgba(249, 115, 22, 0.22) !important;
}

.pk-error {
''','''.pk-card-skeleton :deep(.el-skeleton),
.pk-card-skeleton :deep(.el-skeleton__paragraph),
.pk-card-skeleton :deep(.el-skeleton__item) {
  height: 100%;
  box-sizing: border-box;
}

.pk-overview-panel {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.pk-overview-hero {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 16px 18px;
  border-radius: 18px;
  background: linear-gradient(135deg, rgba(255,255,255,.03), rgba(255,255,255,.01));
  border: 1px solid rgba(148,163,184,.14);
}

.pk-overview-caption {
  margin: 0 0 8px;
  font-size: 11px;
  letter-spacing: .14em;
  text-transform: uppercase;
  color: #94a3b8;
}

.pk-overview-primary {
  font-size: 34px;
  font-weight: 800;
  line-height: 1;
  color: #f8fbff;
}

.pk-trend-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 92px;
  padding: 8px 12px;
  border-radius: 999px;
  font-size: 14px;
  font-weight: 700;
  backdrop-filter: blur(10px);
}

.pk-trend-pill.is-positive {
  color: #dcfce7;
  background: rgba(34, 197, 94, 0.18);
  border: 1px solid rgba(74, 222, 128, 0.3);
}

.pk-trend-pill.is-negative {
  color: #ffe4e6;
  background: rgba(244, 63, 94, 0.18);
  border: 1px solid rgba(251, 113, 133, 0.3);
}

.pk-meta-strip {
  display: grid;
  grid-template-columns: 118px minmax(0, 1fr);
  gap: 10px;
}

.pk-meta-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
  padding: 12px 14px;
  border-radius: 16px;
  background: rgba(15, 23, 42, 0.5);
  border: 1px solid rgba(148, 163, 184, 0.12);
}

.pk-meta-item-name {
  min-width: 0;
}

.pk-meta-label,
.pk-metric-label {
  font-size: 11px;
  letter-spacing: .1em;
  text-transform: uppercase;
  color: #8ea3c7;
}

.pk-meta-value {
  min-width: 0;
  font-size: 14px;
  font-weight: 600;
  color: #eff6ff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.pk-metric-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.pk-metric-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-height: 96px;
  padding: 14px;
  border-radius: 18px;
  border: 1px solid rgba(148, 163, 184, 0.12);
  background: linear-gradient(180deg, rgba(10, 15, 31, 0.88), rgba(15, 23, 42, 0.78));
  box-shadow: inset 0 1px 0 rgba(255,255,255,.03);
}

.pk-metric-value {
  font-size: 22px;
  font-weight: 800;
  line-height: 1.15;
  color: #f8fbff;
}

.pk-metric-value.is-positive {
  color: #86efac;
}

.pk-metric-value.is-negative {
  color: #fda4af;
}

.pk-side-card-a .pk-overview-hero,
.pk-side-card-a .pk-metric-card {
  border-color: rgba(96, 165, 250, 0.18);
}

.pk-side-card-b .pk-overview-hero,
.pk-side-card-b .pk-metric-card {
  border-color: rgba(251, 146, 60, 0.18);
}

.pk-error {
'''),
('''.pk-chart-card {
  overflow: hidden;
}

.pk-chart-card :deep(.el-card__body) {
  padding: 16px;
}
''','''.pk-chart-card {
  overflow: hidden;
  position: relative;
}

.pk-chart-card::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(59,130,246,.06), transparent 45%, rgba(249,115,22,.05));
  pointer-events: none;
}

.pk-chart-card :deep(.el-card__header) {
  position: relative;
  overflow: hidden;
}

.pk-chart-card :deep(.el-card__header)::after {
  content: '';
  position: absolute;
  inset: auto 16px 0 16px;
  height: 1px;
  background: linear-gradient(90deg, rgba(96,165,250,.5), rgba(96,165,250,0), rgba(251,146,60,.45));
}

.pk-chart-card :deep(.el-card__body) {
  position: relative;
  padding: 16px;
}
'''),
('''@keyframes thinkingPulse {
  0% { transform: scale(0.9); opacity: 0.45; }
  60% { transform: scale(1.15); opacity: 1; }
  100% { transform: scale(0.95); opacity: 0.6; }
}
''','''@keyframes pkVsPulse {
  0%, 100% { transform: scale(1); box-shadow: 0 0 0 10px rgba(37,99,235,.08), 0 18px 34px rgba(37,99,235,.22); }
  50% { transform: scale(1.04); box-shadow: 0 0 0 16px rgba(37,99,235,.05), 0 22px 42px rgba(79,70,229,.28); }
}

@keyframes thinkingPulse {
  0% { transform: scale(0.9); opacity: 0.45; }
  60% { transform: scale(1.15); opacity: 1; }
  100% { transform: scale(0.95); opacity: 0.6; }
}
'''),
('''@media (max-width: 960px) {
  .pk-main { padding: 16px; }
  .pk-command-deck { padding: 16px; border-radius: 20px; }
  .page-title { font-size: 24px; }
  .pk-row { grid-template-columns: 1fr; }
  .pk-command-card,
  .pk-control-tower { min-height: auto; }
  .judge-callout,
  .chat-toolbar,
  .chat-input-row { flex-direction: column; align-items: stretch; }
  .chat-toolbar-note { justify-content: center; }
}
''','''@media (max-width: 960px) {
  .pk-main { padding: 16px; }
  .pk-command-deck { padding: 16px; border-radius: 20px; }
  .page-title { font-size: 24px; }
  .pk-row { grid-template-columns: 1fr; }
  .pk-command-card,
  .pk-control-tower { min-height: auto; }
  .pk-overview-hero,
  .pk-meta-strip,
  .pk-metric-grid,
  .judge-callout,
  .chat-toolbar,
  .chat-input-row { grid-template-columns: 1fr; flex-direction: column; align-items: stretch; }
  .chat-toolbar-note { justify-content: center; }
}
''')]
for old,new in replacements:
    if old not in text:
        raise SystemExit('missing style block')
    text = text.replace(old,new,1)
path.write_text(text,encoding='utf-8')
print('style ok')
