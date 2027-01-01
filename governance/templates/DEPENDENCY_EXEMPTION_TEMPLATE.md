# 模板：governance/templates/DEPENDENCY_EXEMPTION_TEMPLATE.md
# 用法：在目标仓库新建 `[依赖豁免]` Issue 时，复制下方正文（从「## 豁免对象」起），替换所有 <...> 占位符。
# 标题： [依赖豁免] <包> <版本> <CVE>（无修复版本，复审截止 YYYY-MM-DD）
# 依据：REPOSITORY_GUIDELINES §22.2 / ADR-0037；先做可达性分析，再建 Issue；告警 dismiss 为 tolerable_risk 并引用本 Issue。
# 纪律：有修复版本的告警不得豁免；`[依赖阻塞]` 跟踪 Issue 不是豁免；release CHANGELOG 不要写 closes #<本 Issue>。

## 豁免对象

- 包：`<包名> <当前版本>`（manifest：`<path/a>`、`<path/b>`；逐条列出）
- 漏洞：`<CVE-YYYY-NNNNN>` / `<GHSA-xxxx-xxxx-xxxx>` —— <一句话描述：受影响 API/函数、触发条件>
- 严重级：<critical / high / medium / low>（Dependabot 告警号：`#<n>`、`#<m>`）
- 修复版本：<OSV 无 `fixed` 事件（`last_affected=<版本>`），PyPI 最新版本即 <版本>，暂无升级路径；或：Advisory 标注修复版 <ver>，但 <平台/渠道> 无该版本（<YYYY-MM-DD 实测：<证据>>）>

## 可达性

- 仓内检索：`<检索命令>` → <命中 N 处 / 0 命中；命中文件与结论>。
- 调用路径：<运行期 / 测试期 / 构建期 / dev 依赖；是否进入实际分发产物；触发前提（crafted 输入 / 本地权限 / 外部暴露）是否成立>。
- 结论：<未进入实际执行路径 / 仅测试或开发依赖 / 条件受限不可达 / 仅传递依赖且不在分发产物>；残余风险：<一句话>。

## 处置

- 豁免动作：Dependabot 告警 `<#n>`、`<#m>` 以 `tolerable_risk` dismiss，comment 引用本 Issue。
- 门禁豁免：`<.github/workflows/xxx.yml>` 的 pip-audit 命令加 `--ignore-vuln <CVE-ID>`（如适用同时加 `--ignore-vuln <GHSA-ID>`）；其余公告仍一律拦截。<如无此类 workflow：本仓无 dependency-audit / pip-audit workflow，无需添加 --ignore-vuln。>
- 复审截止：**<YYYY-MM-DD>**；到期前复查上游修复版本，发布后立即升级、移除 `--ignore-vuln` 并关闭本 Issue。
- 解除条件（任一）：<上游发布修复版本 / 本仓依赖升级路径打通 / 更换依赖方案>。
- 留痕提醒：release CHANGELOG / PR 正文不要使用 `closes #<本 Issue>`，避免发布合并时自动关闭豁免记录。
