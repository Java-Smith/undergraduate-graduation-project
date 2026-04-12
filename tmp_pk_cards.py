from pathlib import Path
path = Path(r'e:\cursor\workspace_test\src\views\FundPkRoomPage.vue')
text = path.read_text(encoding='utf-8')
replacements = [
('''              <div v-else-if="leftFundDetail" class="pk-descriptions-wrapper">
                <el-descriptions
                  :column="2"
                  border
                  size="small"
                  class="pk-descriptions"
                >
                  <el-descriptions-item label="基金名称">
                    {{ leftFundDetail.baseInfo.name }}
                  </el-descriptions-item>
                  <el-descriptions-item label="基金代码">
                    {{ leftFundDetail.baseInfo.code }}
                  </el-descriptions-item>
                  <el-descriptions-item label="当前单位净值">
                    <span class="value-strong">
                      {{ leftFundDetail.baseInfo.nav.toFixed(4) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="近一年收益率">
                    <span
                      :class="[
                        'value-tag',
                        leftFundDetail.baseInfo.oneYearReturn >= 0 ? 'positive' : 'negative'
                      ]"
                    >
                      {{ formatPercent(leftFundDetail.baseInfo.oneYearReturn) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="夏普比率">
                    <span class="value-strong">
                      {{ leftFundDetail.baseInfo.sharpeRatio.toFixed(2) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="最大回撤">
                    <span class="value-tag negative">
                      {{ formatPercent(leftFundDetail.baseInfo.maxDrawdown) }}
                    </span>
                  </el-descriptions-item>
                </el-descriptions>
              </div>
''','''              <div v-else-if="leftFundDetail" class="pk-overview-panel pk-overview-panel-a">
                <div class="pk-overview-hero">
                  <div>
                    <p class="pk-overview-caption">核心净值锚点</p>
                    <div class="pk-overview-primary">{{ leftFundDetail.baseInfo.nav.toFixed(4) }}</div>
                  </div>
                  <div :class="['pk-trend-pill', leftFundDetail.baseInfo.oneYearReturn >= 0 ? 'is-positive' : 'is-negative']">
                    {{ formatPercent(leftFundDetail.baseInfo.oneYearReturn) }}
                  </div>
                </div>
                <div class="pk-meta-strip">
                  <div class="pk-meta-item">
                    <span class="pk-meta-label">基金代码</span>
                    <span class="pk-meta-value">{{ leftFundDetail.baseInfo.code }}</span>
                  </div>
                  <div class="pk-meta-item pk-meta-item-name">
                    <span class="pk-meta-label">基金名称</span>
                    <span class="pk-meta-value">{{ leftFundDetail.baseInfo.name }}</span>
                  </div>
                </div>
                <div class="pk-metric-grid">
                  <div class="pk-metric-card pk-metric-card-return">
                    <span class="pk-metric-label">近一年收益率</span>
                    <strong :class="['pk-metric-value', leftFundDetail.baseInfo.oneYearReturn >= 0 ? 'is-positive' : 'is-negative']">{{ formatPercent(leftFundDetail.baseInfo.oneYearReturn) }}</strong>
                  </div>
                  <div class="pk-metric-card pk-metric-card-sharpe">
                    <span class="pk-metric-label">夏普比率</span>
                    <strong class="pk-metric-value">{{ leftFundDetail.baseInfo.sharpeRatio.toFixed(2) }}</strong>
                  </div>
                  <div class="pk-metric-card pk-metric-card-drawdown">
                    <span class="pk-metric-label">最大回撤</span>
                    <strong class="pk-metric-value is-negative">{{ formatPercent(leftFundDetail.baseInfo.maxDrawdown) }}</strong>
                  </div>
                </div>
              </div>
'''),
('''              <div v-else-if="rightFundDetail" class="pk-descriptions-wrapper">
                <el-descriptions
                  :column="2"
                  border
                  size="small"
                  class="pk-descriptions"
                >
                  <el-descriptions-item label="基金名称">
                    {{ rightFundDetail.baseInfo.name }}
                  </el-descriptions-item>
                  <el-descriptions-item label="基金代码">
                    {{ rightFundDetail.baseInfo.code }}
                  </el-descriptions-item>
                  <el-descriptions-item label="当前单位净值">
                    <span class="value-strong">
                      {{ rightFundDetail.baseInfo.nav.toFixed(4) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="近一年收益率">
                    <span
                      :class="[
                        'value-tag',
                        rightFundDetail.baseInfo.oneYearReturn >= 0 ? 'positive' : 'negative'
                      ]"
                    >
                      {{ formatPercent(rightFundDetail.baseInfo.oneYearReturn) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="夏普比率">
                    <span class="value-strong">
                      {{ rightFundDetail.baseInfo.sharpeRatio.toFixed(2) }}
                    </span>
                  </el-descriptions-item>
                  <el-descriptions-item label="最大回撤">
                    <span class="value-tag negative">
                      {{ formatPercent(rightFundDetail.baseInfo.maxDrawdown) }}
                    </span>
                  </el-descriptions-item>
                </el-descriptions>
              </div>
''','''              <div v-else-if="rightFundDetail" class="pk-overview-panel pk-overview-panel-b">
                <div class="pk-overview-hero">
                  <div>
                    <p class="pk-overview-caption">核心净值锚点</p>
                    <div class="pk-overview-primary">{{ rightFundDetail.baseInfo.nav.toFixed(4) }}</div>
                  </div>
                  <div :class="['pk-trend-pill', rightFundDetail.baseInfo.oneYearReturn >= 0 ? 'is-positive' : 'is-negative']">
                    {{ formatPercent(rightFundDetail.baseInfo.oneYearReturn) }}
                  </div>
                </div>
                <div class="pk-meta-strip">
                  <div class="pk-meta-item">
                    <span class="pk-meta-label">基金代码</span>
                    <span class="pk-meta-value">{{ rightFundDetail.baseInfo.code }}</span>
                  </div>
                  <div class="pk-meta-item pk-meta-item-name">
                    <span class="pk-meta-label">基金名称</span>
                    <span class="pk-meta-value">{{ rightFundDetail.baseInfo.name }}</span>
                  </div>
                </div>
                <div class="pk-metric-grid">
                  <div class="pk-metric-card pk-metric-card-return">
                    <span class="pk-metric-label">近一年收益率</span>
                    <strong :class="['pk-metric-value', rightFundDetail.baseInfo.oneYearReturn >= 0 ? 'is-positive' : 'is-negative']">{{ formatPercent(rightFundDetail.baseInfo.oneYearReturn) }}</strong>
                  </div>
                  <div class="pk-metric-card pk-metric-card-sharpe">
                    <span class="pk-metric-label">夏普比率</span>
                    <strong class="pk-metric-value">{{ rightFundDetail.baseInfo.sharpeRatio.toFixed(2) }}</strong>
                  </div>
                  <div class="pk-metric-card pk-metric-card-drawdown">
                    <span class="pk-metric-label">最大回撤</span>
                    <strong class="pk-metric-value is-negative">{{ formatPercent(rightFundDetail.baseInfo.maxDrawdown) }}</strong>
                  </div>
                </div>
              </div>
''')]
for old,new in replacements:
    if old not in text:
        raise SystemExit('missing template block')
    text = text.replace(old,new,1)
path.write_text(text,encoding='utf-8')
print('template ok')
