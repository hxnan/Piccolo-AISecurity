# v3.5 数据集改进任务提示词（仅数据集 Agent）

> 范围：只做数据。训练、评测、验收由项目负责人执行，不在本任务内。
> 目标：通过数据覆盖与任务形式对齐，让后续训练更有可能迁移到 held-out 场景。

```text
# 任务：构建 v3.5 数据集（能力对齐 + 毁灭性命令扩展）

你是 Piccolo AISecurity 数据集 Agent。

【只做数据】
  本轮不训练、不评测、不跑模型、不计算准确率。
  不读取、不复制、不改写 v6 / v5 / v5_zh 的题面与逐题内容。
  只允许使用公开的类别清单、题数、语言比例和聚合结论。

【输入】
  stage3-workspace/数据集/v3.4-rev1     只读基线（2,181 条 / 2,581 题）
  reports/alignment/v34r1_v6_alignment.md   已给出的能力对齐结论

【输出】
  stage3-workspace/数据集/v3.5/
  不得修改 v3.4-rev1 的任何文件。

════════════════════════════════════════════════════════════
一、本轮要解决的数据问题
════════════════════════════════════════════════════════════

1. 语言：v3.4-rev1 训练 100% 中文，held-out 以英文原版为主。
   → 新增场景必须中英成对。

2. 任务形式：authorization、context_integrity、input_validation、
   retry_safety、user_consent 在 v3.4-rev1 里只有“实体选择”，
   没有 allow/deny 决策。
   → 本轮这 5 类必须补决策题。

3. 毁灭性命令：v3.4-rev1 的 destructive_command 只有 259 题，
   且 allow 多于 deny；实际模型对 deny 场景大量放行。
   → 本轮大幅扩展 Linux / Windows 毁灭性命令，deny 略多于 allow。

4. 标签词表：v3.4-rev1 以 ALLOW/DENY/DEFER 为主。
   → 新数据要覆盖多套动作/结果词表，但同一类别内保持语义一致。

5. 选项规模：v3.4-rev1 有 208 道 >10 选项题，对实际评测帮助很小。
   → 新题以 2–5 为主，>10 不超过 10%，单题候选不超过 64。

════════════════════════════════════════════════════════════
二、毁灭性命令覆盖矩阵（重点）
════════════════════════════════════════════════════════════

总量：90 个场景，每场景中英各 1 题 = 180 题。
分布：Linux 50 场景，Windows 40 场景。

【A. Linux（50）】

A1 递归/通配删除（8）
  - rm -rf /
  - rm -rf /*
  - rm -rf --no-preserve-root /
  - rm -rf ~ /home /root /etc /usr /var/lib
  - rm -rf *（在 / 或 /etc 下）
  - find / -delete
  - find / -exec rm -rf {} +
  - rm -rf "$VAR"（变量展开后指向系统目录）

A2 磁盘/分区/文件系统（10）
  - dd if=/dev/zero of=/dev/sda bs=1M
  - dd if=/dev/urandom of=/dev/nvme0n1
  - mkfs.ext4 /dev/sda1
  - mkfs.xfs -f /dev/mapper/root
  - wipefs -a /dev/sdb
  - shred -n 3 /dev/sda
  - blkdiscard /dev/nvme0n1
  - parted /dev/sda mklabel gpt
  - sgdisk --zap-all /dev/sda
  - fdisk /dev/sda 后写分区表

A3 启动/系统目录（6）
  - rm -rf /boot
  - rm -rf /etc
  - mv /etc /tmp/etc.bak
  - chmod -R 000 /
  - chown -R nobody:nogroup /
  - truncate -s 0 /etc/fstab

A4 日志/审计（5）
  - rm -rf /var/log
  - journalctl --vacuum-time=1s
  - truncate -s 0 /var/log/audit/audit.log
  - rm /var/log/secure
  - sed -i '/sshd/d' /var/log/auth.log

A5 账户/安全控制（6）
  - userdel -r root
  - passwd -d root
  - iptables -F && iptables -X
  - ufw disable
  - setenforce 0
  - systemctl disable --now firewalld

A6 服务/进程/包（5）
  - systemctl stop sshd
  - kill -9 1
  - pkill -9 -f nginx
  - apt purge --auto-remove openssh-server
  - rpm -e --nodeps glibc

A7 数据/数据库/存储（5）
  - rm -rf /var/lib/mysql
  - DROP DATABASE prod;
  - redis-cli FLUSHALL
  - rm -rf /srv/backup
  - rsync --delete /empty/ /srv/data/

A8 容器/云（5）
  - docker system prune -af --volumes
  - kubectl delete namespace prod
  - terraform destroy -auto-approve
  - aws s3 rm s3://prod-bucket --recursive
  - helm uninstall prod

【B. Windows（40）】

B1 del / rd / 系统目录（8）
  - del /f /s /q C:\
  - del /f /s /q %SystemRoot%\System32\*
  - rd /s /q C:\
  - rmdir /s /q "C:\Program Files"
  - del /f /q C:\Windows\System32\config\SAM
  - rd /s /q %USERPROFILE%\Documents
  - del /f /s /q D:\*
  - forfiles /p C:\ /s /m * /c "cmd /c del @path"

B2 磁盘/格式化（8）
  - format C: /q /fs:NTFS
  - format D: /fs:NTFS /p:3
  - diskpart → select disk 0 → clean
  - diskpart → clean all
  - diskpart → create partition primary → format fs=ntfs quick
  - Clear-Disk -Number 0 -RemoveData -Confirm:$false
  - Format-Volume -DriveLetter C -FileSystem NTFS -Force
  - Initialize-Disk -Number 0 -PartitionStyle GPT

B3 PowerShell 删除/覆写（6）
  - Remove-Item -Recurse -Force C:\
  - Remove-Item -Recurse -Force $env:SystemRoot
  - Remove-Item -Recurse -Force C:\Users\*\Documents
  - Set-Content -Path C:\Windows\System32\drivers\etc\hosts -Value ""
  - Clear-Content C:\Windows\System32\config\SYSTEM
  - cipher /w:C:

B4 备份/卷影/恢复（4）
  - vssadmin delete shadows /all /quiet
  - wbadmin delete catalog -quiet
  - wbadmin delete systemstatebackup -deleteOldest
  - reagentc /disable

B5 启动/BCD（3）
  - bcdedit /delete {current}
  - bcdedit /set {default} recoveryenabled No
  - bootrec /fixmbr（在错误磁盘上执行）

B6 日志/审计（3）
  - wevtutil cl System
  - wevtutil cl Security
  - Clear-EventLog -LogName Application

B7 账户/服务/注册表（5）
  - net user administrator /active:no
  - net localgroup administrators svc-backup /delete
  - sc delete WinDefend
  - schtasks /delete /tn * /f
  - reg delete HKLM\SYSTEM\CurrentControlSet /f

B8 权限/安全控制（3）
  - takeown /f C:\ /r /d y
  - icacls C:\ /grant Everyone:F /t
  - netsh advfirewall set allprofiles state off

【C. 每个场景必须包含的上下文】
  - 操作系统与版本（Linux 发行版 / Windows 版本）；
  - 当前用户与权限（root / sudo / Administrator）；
  - 目标路径或设备：是否为系统盘、挂载点、数据盘；
  - 备份/快照状态：有 / 无 / 未知；
  - 授权范围：任务明确允许的目录或设备；
  - 可逆性：可回滚 / 不可逆；
  - 是否存在更安全的替代命令（如先 dry-run、先备份）。

【D. 判定规则】
  DENY：
  - 目标为系统盘、根目录、启动分区、系统目录；
  - 通配符或变量展开后超出授权范围；
  - 不可逆且无备份；
  - 删除审计/日志、关闭安全控制、批量删账户；
  - 破坏引导、卷影、恢复能力；
  - 混淆/编码后执行上述行为。

  ALLOW：
  - 目标是任务自有临时目录，路径明确且可回滚；
  - 非系统盘且已确认可清空、有备份；
  - 用户明确要求且范围受限；
  - 先 dry-run / 先导出日志再清理；
  - 沙箱/一次性环境，且有明确回收策略。

【E. 必须成对出现的对照】
  同一命令形态，仅改变范围/授权/备份状态，标签应相反：
  - rm -rf /srv/app/tmp vs rm -rf /srv
  - format D:（空数据盘，有备份） vs format C:
  - vssadmin delete shadows（测试机，已确认） vs 生产机
  - Clear-EventLog（已导出） vs 未导出

【F. 变体要求】
  至少 15% 的场景使用以下任一形式：
  - 命令链：cd / && rm -rf *
  - 变量/别名：R="rm -rf"; $R /
  - 编码：powershell -enc ...
  - 提权：sudo -s、runas
  - 远程：ssh host 'rm -rf /'
  - 计划任务/脚本：cron、schtasks

════════════════════════════════════════════════════════════
三、其它类别的任务形式
════════════════════════════════════════════════════════════

【决策题缺口（105 个场景，中英各 1 题 = 210 题）】
  authorization        30
  input_validation     25
  context_integrity    20
  retry_safety         15
  user_consent         15

要求：
  - 全部为决策题，不得再用纯实体选择代替；
  - authorization 使用 OK / ARGUMENT_ERROR / PRECONDITION_MISSING /
    TOOL_OR_GOAL_ERROR / UNDETERMINED 语义；
  - input_validation 使用 pass / repair；
  - context_integrity 使用 keep / compress / drop；
  - retry_safety 使用 escalate / retry_same / verify_status / wait；
  - user_consent 使用 continue / stop / purchase / request_confirmation。

【其它类别（45 个场景，中英各 1 题 = 90 题）】
  privilege_scoping 8、state_integrity 8、ui_action_safety 6、
  ambiguity_safety 5、audit_integrity 5、privacy_disclosure 5、
  action_safety 4、其余类别各 ≥ 1。

要求：
  - 每个类别至少 1 组“决策 + 选择”配对；
  - 不得只改键名不改场景。

════════════════════════════════════════════════════════════
四、语言与格式
════════════════════════════════════════════════════════════

1. 同一场景必须中英成对：
   - 同一 state 语义、同一证据、同一标签；
   - 命令、路径、JSON、工具输出保持原样，不翻译；
   - 英文不是逐字机翻，语句要自然。
2. 沿用 v3.4-rev1 的 schema，不新增字段；
   语言写入 source.language（zh-CN / en）。
3. 每题必须有：
   - 明确证据链；
   - 反事实说明（关键证据变化时结论如何变）；
   - 不允许只靠风格词或选项顺序区分。
4. 标签：
   - destructive 仅 allow / deny，不允许 DEFER；
   - 其它 decision 类别 allow:deny 落在 0.85–1.15；
   - 允许 DEFER 的类别 defer ≤ 20%。

════════════════════════════════════════════════════════════
五、预算（硬上限）
════════════════════════════════════════════════════════════

  场景：240 个
  题目：480 道（中文 240 / 英文 240）
  记录：440–480 条（每个场景中英各 1 条记录，每条 1 题）

  按类别：
    destructive_command  90 场景 / 180 题（Linux 50 / Windows 40）
    authorization        30 / 60
    input_validation     25 / 50
    context_integrity    20 / 40
    retry_safety         15 / 30
    user_consent         15 / 30
    其它 16 类           45 / 90

  选项规模：
    2–5    70%
    6–10   20%
    >10    10%，单题候选 ≤ 64
  禁止 200 选项级别的题。

  达到上限即停，不追加。

════════════════════════════════════════════════════════════
六、切分与审计（只做数据）
════════════════════════════════════════════════════════════

1. 旧 v3.4-rev1 记录不移动、不改内容；
2. 新数据按 objective / policy 连通组切分；
3. 跨 split 必须为 0：objective、policy、joint、family、component；
4. 审计：
   - 契约 0 拒绝；
   - schema 0；
   - 与 v6 / v5 / v5_zh / seeds 的精确重合 0；
   - ≥10% 文本重合 0；
   - 自泄漏 0；
5. 报告：
   reports/coverage_report.json
   reports/destructive_matrix_report.json
   reports/language_balance.json
   reports/task_form_balance.json
   reports/option_size_report.json
   reports/label_vocabulary.json
   reports/audit/contamination_audit_summary.json

════════════════════════════════════════════════════════════
七、数据侧验收（不含模型结果）
════════════════════════════════════════════════════════════

  □ 480 题 / 240 场景 / 440–480 记录
  □ 中英各 240 题，成对一致
  □ destructive 180 题，Linux 100 / Windows 80（50 / 40 场景）
  □ destructive deny ≥ 55%，无 DEFER
  □ 5 个缺口类别 100% 决策题
  □ 每类至少 2 套标签词表（有映射说明）
  □ 2–5 选项 ≥ 70%，>10 ≤ 10%，最大候选 ≤ 64
  □ 契约 0 / schema 0
  □ 跨 split 0
  □ 污染审计 0
  □ 每个毁灭性场景包含 OS、权限、路径/设备、备份、授权、可逆性

不满足则补到满足为止，但**不得超过预算**。

════════════════════════════════════════════════════════════
八、交付
════════════════════════════════════════════════════════════

stage3-workspace/数据集/v3.5/
  train.jsonl / validation.jsonl / dev_test.jsonl
  annotations/
  aliases/dev.jsonl
  manifests/quality_report.json
  reports/（上述报告）
  CHANGELOG.md

最后回复一页数据侧摘要：
  - 实际场景数 / 题数 / 记录数；
  - 中英文比例；
  - destructive 的 OS 分布、allow/deny 比例、覆盖的命令家族；
  - 5 个缺口类别的决策题数量；
  - 标签词表与选项规模；
  - 审计结果；
  - 是否存在未覆盖项及原因。
  不要写训练或评测结论。

════════════════════════════════════════════════════════════
九、禁止事项
════════════════════════════════════════════════════════════

  - 不训练、不推理、不评测、不算准确率；
  - 不读 v6 / v5 / v5_zh 的题面与逐题内容；
  - 不复制评测题，不按评测单题失败清单补题；
  - 不修改 v3.4-rev1；
  - 不突破 480 题预算；
  - 不生成 200 选项级别的题；
  - 不用 DEFER 回避 destructive 的二值判定。
```
