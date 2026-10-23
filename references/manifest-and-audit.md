# 清单与本地审计

清单用于区分预期、实际观测和未知；工具不会访问门户，也不能证明签证官已阅读。文件名一致不证明版本一致，文件总数一致也不证明没有隐藏类别。

## 输出约定

建议保留：

- `application_review_state.json`：类别及分支、选择依据、官方来源与核验日期、申请编号（如适用）、阶段、本人已确认事实、表格变更、待办、未核验项及授权状态。只保留本次判断所需的身份和地域信息；未确认资格时记录候选类别与缺口。
- 访问目的材料：保留可编辑稿（如 `prepared/purpose-of-visit.md` 或已有文档格式），按接收方要求导出提交版本；复核记录中标明关键陈述的事实来源及未确认项。文件组合依申请需要，不强制生成独立说明信或 PDF。
- `attachment_manifest.json`：下面的可审计清单。
- 简洁的本人复核清单：最终文件路径、重点页、需本人确认内容、实际未完成项。
- `submitted/`：正式申请、接收确认、付款收据、当前通知。记录文件下载来源；不把提交前草稿重命名成正式版。

结构示例（文件名、计数和时间均为演示值，不来自真实申请）：

```json
{
  "application_ref": "EXAMPLE-REF",
  "files": [
    {
      "id": "purpose",
      "path": "prepared/purpose-current.pdf",
      "portal_filename": "purpose-current.pdf",
      "disposition": "active",
      "purpose": "visit purpose and proposed itinerary",
      "sha256": "填实际本地文件的64位小写SHA-256",
      "max_bytes": null,
      "upload": {
        "status": "received",
        "uploaded_sha256": "填本次实际选入上传的本地版本SHA-256",
        "evidence": "tmp/portal-capture.txt: received filename and category"
      }
    },
    {
      "id": "old-note",
      "portal_filename": "old-note.pdf",
      "disposition": "remove",
      "deletion": {
        "action_executed": true,
        "evidence": "tmp/deletion-capture.txt: explicit delete confirmation for old-note.pdf"
      }
    }
  ],
  "portal_inventory": {
    "source": "tmp/reopened-portal-capture.txt",
    "observed_at": "2000-01-01T00:00:00Z",
    "scope": "visible_categories",
    "filenames": ["purpose-current.pdf"],
    "declared_count": 1
  }
}
```

`max_bytes` 填当前门户核验到的字节上限；`null` 表示未配置，脚本会跳过大小检查，不能据此声称满足上传限制。示例时间应替换为实际观测时间。`uploaded_sha256` 是 agent 对本次选中源文件的记录，不是门户返回或远端文件哈希；工具无法据此证明远端字节一致。无法重新下载时保留这个验证边界。

`scope`：

- `visible_categories`：只有当前界面可见分组。文件不存在只能称“当前未显示”。
- `all_application_records`：有依据认定清单覆盖全部申请记录，例如正式提交版 supporting evidence 和提交后全量 Received 列表相互核对。不能为了通过校验随意改这个标签。

若无法取得全量清单，保留有限核验结果和实际删除操作证据，向本人说明门户可见性限制；脚本返回未完成不代表应无限重试或要求重复提交申请。

## 运行

```bash
python3 /path/to/visa-application/scripts/audit_manifest.py /path/to/attachment_manifest.json
```

将 `/path/to/visa-application` 替换为本技能的实际目录；脚本仅依赖 Python 3 标准库，可从任意工作目录运行。清单中相对 `path` 以 manifest 所在目录为基准。脚本只读文件，输出 JSON，不操作网页、不替你决定事实或授权提交。

退出码：`0` 表示本地哈希、清单和记录的全量范围检查通过；`1` 是具体不一致或输入错误；`2` 是观测范围不完整，不能确认全量状态。缺少删除/接收证据记录、尚未 Received、要求删除的文件仍存在，以及上传版本哈希与本地最新版不一致均报错。

哈希和计数审计不能代替渲染 PDF、核实表格答案或真正执行门户删除。
