from pathlib import Path

p = Path(r'e:\cursor\workspace_test\src\views\FundPkRoomPage.vue')
text = p.read_text(encoding='utf-8')
start = text.index('<style scoped>')
new = '''<style scoped>
.fund-pk-page {
  min-height: 100%;
  background: radial-gradient(circle at top left, #0b1635 0, #050816 45%, #020617 100%);
  color: #e5edff;
}

.pk-main {
  padding: 18px 32px 28px;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.page-hero {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  padding: 20px 24px;
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-radius: 16px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.2), transparent 48%), rgba(15, 23, 42, 0.78);
  box-shadow: 0 16px 38px rgba(0, 0, 0, 0.24);
}

.page-eyebrow {
  margin: 0 0 6px;
  font-size: 12px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #93c5fd;
}

.page-title {
  margin: 0;
  font-size: 28px;
  line-height: 1.2;
  color: #f8fbff;
}

.page-summary {
  max-width: 560px;
  margin: 0;
  font-size: 13px;
  line-height: 1.8;
  color: #9fb0d4;
}

.pk-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 12px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.25), transparent 55%), rgba(15, 23, 42, 0.85);
  border: 1px solid rgba(148, 163, 184, 0.35);
  box-shadow: 0 18px 40px rgba(0, 0, 0, 0.35);
}

.pk-input-group {
  display: flex;
  flex: 1;
  gap: 8px;
}

.pk-input {
  max-width: 320px;
}

.pk-input-label {
  font-size: 13px;
  color: #9ca3af;
  padding: 0 4px;
}

.pk-actions {
  display: flex;
  gap: 8px;
}

.pk-btn {
  min-width: 120px;
}

.pk-awaken-btn {
  min-width: 164px;
}

.content-grid {
  margin-top: 12px;
  min-height: calc(100vh - 250px);
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(380px, 1fr);
  gap: 16px;
  align-items: stretch;
}

.left-panel,
.right-panel {
  min-height: 0;
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.right-panel {
  position: relative;
}

.card,
.pk-side-card,
.pk-chart-card,
.ai-card {
  border-radius: 14px;
  background: radial-gradient(circle at top left, rgba(37, 99, 235, 0.18), transparent 50%), rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(148, 163, 184, 0.3);
  color: #e5edff;
  box-shadow: 0 14px 35px rgba(15, 23, 42, 0.75);
}

.card :deep(.el-card__header),
.ai-card :deep(.el-card__header) {
  padding: 12px 16px;
  border-bottom: 1px solid rgba(51, 65, 85, 0.8);
  background: linear-gradient(90deg, rgba(15, 23, 42, 0.9), rgba(15, 23, 42, 0.6));
}

.card :deep(.el-card__body) {
  padding: 14px 16px 16px;
}

.ai-card {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
}

.ai-card :deep(.el-card__body) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: #e5edff;
}

.card-header-tag {
  font-size: 12px;
  color: #cbd5f5;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(37, 99, 235, 0.18);
  border: 1px solid rgba(37, 99, 235, 0.4);
}

.card-header-sub,
.pk-placeholder,
.chat-disabled-tip {
  font-size: 12px;
  color: #9ca3af;
}

.pk-row,
.pk-side {
  margin: 0;
  display: flex;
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

.pk-error {
  font-size: 13px;
  color: #fecaca;
}

.chart-wrapper {
  position: relative;
  width: 100%;
}

.chart-mask {
  position: absolute;
  inset: 0;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  background: radial-gradient(circle, rgba(15, 23, 42, 0.96), rgba(15, 23, 42, 0.96));
  border-radius: 10px;
  border: 1px dashed rgba(148, 163, 184, 0.6);
  text-align: center;
  color: #9ca3af;
}

.pk-comparison-table {
  min-width: 520px;
  --el-table-bg-color: rgba(30, 34, 45, 0.9);
  --el-table-tr-bg-color: rgba(30, 34, 45, 0.9);
  --el-fill-color-blank: rgba(30, 34, 45, 0.9);
  --el-bg-color: rgba(30, 34, 45, 0.9);
  --el-table-border-color: rgba(71, 85, 105, 0.58);
  --el-table-header-bg-color: rgba(15, 23, 42, 0.95);
  --el-table-header-text-color: #e0e0e0;
  --el-text-color-regular: #e0e0e0;
  --el-text-color-primary: #e0e0e0;
}

.ai-panel {
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: 100%;
  height: 100%;
  min-height: 0;
}

.chat-stream {
  flex: 1;
  min-height: 0;
  padding: 16px;
  overflow-y: auto;
  border-radius: 12px;
  border: 1px solid rgba(51, 65, 85, 0.9);
  background: radial-gradient(circle at top left, rgba(59, 130, 246, 0.12), transparent 60%), rgba(15, 23, 42, 0.94);
}

.chat-stream::-webkit-scrollbar {
  width: 8px;
}

.chat-stream::-webkit-scrollbar-track {
  background: rgba(15, 23, 42, 0.35);
  border-radius: 999px;
}

.chat-stream::-webkit-scrollbar-thumb {
  background: rgba(100, 116, 139, 0.58);
  border-radius: 999px;
}

.chat-message-row {
  display: flex;
  margin-bottom: 10px;
  font-size: 13px;
}

.chat-message-row.user {
  justify-content: flex-end;
}

.avatar {
  width: 24px;
  height: 24px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  margin: 0 4px;
  background: radial-gradient(circle at top, #22c55e, #16a34a);
  color: #ecfdf5;
}

.avatar.user {
  background: radial-gradient(circle at top, #3b82f6, #1d4ed8);
}

.message-bubble {
  max-width: 92%;
  padding: 12px 14px;
  border-radius: 14px;
  line-height: 1.85;
  word-break: break-word;
}

.chat-message-row.ai .message-bubble {
  border-bottom-left-radius: 4px;
  background: rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(55, 65, 81, 0.8);
}

.chat-message-row.user .message-bubble {
  border-bottom-right-radius: 4px;
  background: linear-gradient(135deg, #2563eb, #4f46e5);
  border: 1px solid rgba(191, 219, 254, 0.7);
}

.chat-message-row.is-diagnosis .message-bubble {
  width: 100%;
  max-width: 100%;
  padding: 14px 16px;
  border-radius: 16px;
  background: linear-gradient(180deg, rgba(8, 47, 73, 0.92), rgba(15, 23, 42, 0.96));
  border-color: rgba(59, 130, 246, 0.38);
}

.message-title {
  margin-bottom: 8px;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #93c5fd;
}

.message-content:deep(h2) {
  margin: 18px 0 14px;
  padding: 10px 14px 10px 16px;
  border-left: 4px solid rgba(125, 211, 252, 0.9);
  border-radius: 10px;
  background: linear-gradient(90deg, rgba(8, 47, 73, 0.78), rgba(15, 23, 42, 0.28) 72%), rgba(15, 23, 42, 0.72);
  box-shadow: inset 0 1px 0 rgba(186, 230, 253, 0.08), 0 10px 24px rgba(2, 6, 23, 0.26);
  font-size: 17px;
  color: #f8fbff;
}

.message-content:deep(p),
.message-content:deep(ul),
.message-content:deep(ol) {
  margin: 0 0 12px;
}

.message-content:deep(strong) {
  color: #dbeafe;
}

.message-content:deep(code) {
  padding: 1px 6px;
  border-radius: 6px;
  background: rgba(15, 23, 42, 0.78);
  color: #93c5fd;
}

.message-bubble.pending {
  color: #bfdbfe;
  box-shadow: 0 0 24px rgba(37, 99, 235, 0.12);
}

.message-bubble.pending .message-content:deep(p:first-child)::before {
  content: '';
  display: inline-block;
  width: 8px;
  height: 8px;
  margin-right: 8px;
  border-radius: 999px;
  background: currentColor;
  animation: thinkingPulse 1.4s ease-in-out infinite;
}

.message-bubble.streaming .message-content::after {
  content: '|';
  display: inline-block;
  margin-left: 2px;
  color: #7dd3fc;
  animation: caretBlink 0.9s step-end infinite;
}

.pk-chat-empty {
  text-align: center;
  color: #94a3b8;
  padding: 32px 12px;
}

.empty-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 11px;
  letter-spacing: 0.12em;
  color: #93c5fd;
  border: 1px solid rgba(96, 165, 250, 0.35);
  background: rgba(37, 99, 235, 0.14);
}

.chat-toolbar,
.chat-input-row {
  display: flex;
  gap: 8px;
}

.chat-input-row {
  padding-top: 10px;
  border-top: 1px solid rgba(51, 65, 85, 0.82);
}

.chat-input {
  flex: 1;
}

.fund-pk-page,
.fund-pk-page *,
.fund-pk-page *::before,
.fund-pk-page *::after {
  box-sizing: border-box;
}

.pk-toolbar :deep(.el-input__inner),
.chat-input :deep(.el-textarea__inner) {
  background-color: rgba(15, 23, 42, 0.9);
  border-color: rgba(55, 65, 81, 0.9);
  color: #e5edff;
}

:deep(.el-button--primary) {
  --el-button-bg-color: #2563eb;
  --el-button-border-color: #2563eb;
}

:deep(.el-button--success) {
  --el-button-bg-color: #16a34a;
  --el-button-border-color: #16a34a;
}

@keyframes thinkingPulse {
  0% { transform: scale(0.9); opacity: 0.45; }
  60% { transform: scale(1.15); opacity: 1; }
  100% { transform: scale(0.95); opacity: 0.6; }
}

@keyframes caretBlink {
  0%, 45% { opacity: 1; }
  46%, 100% { opacity: 0; }
}

@media (max-width: 1400px) {
  .content-grid { grid-template-columns: 1fr; }
  .page-hero { flex-direction: column; align-items: flex-start; }
  .right-panel { min-height: 720px; }
}

@media (max-width: 960px) {
  .pk-main { padding: 16px; }
  .pk-toolbar,
  .pk-input-group { flex-direction: column; }
}
</style>
'''
p.write_text(text[:start] + new, encoding='utf-8')
print('ok')
