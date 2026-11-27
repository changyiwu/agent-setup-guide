---
name: setup-elevenlabs
description: 連接 ElevenLabs 官方遠端 MCP，使用配音、語音轉錄、音效生成、聲音設計及 ElevenAgents 管理。說「連接 ElevenLabs」「設定 ElevenLabs MCP」「用 ElevenLabs 配音」時載入。
---

# 連接 ElevenLabs

完整教學見 `guides/10-連接-ElevenLabs.md`。

使用官方遠端 MCP `https://api.elevenlabs.io/v1/mcp`。瀏覽器 OAuth 授權至選定的 ElevenLabs 工作區，免 API Key 和本機 MCP 套件。

## 步驟

1. **檢查環境**。辨識目前作業系統、使用者指定的 agent、版本及設定位置。先確認可連到 `api.elevenlabs.io`，未授權收到 HTTP 401 表示服務可達。用下表確認 `elevenlabs` 的既有註冊及範圍。有同名項目時，只回報網址和狀態，遮蔽敏感欄位。網址一致就沿用，網址不同先確認要改哪一筆。
2. **註冊伺服器**。依授權範圍新增下表的 `elevenlabs` 項目，合併到原有設定。若使用者尚未授權修改設定，先列出設定位置和將新增的項目並取得同意。若使用不同資料駐留區域，依 [ElevenLabs 官方區域表](https://elevenlabs.io/docs/eleven-agents/operate/hosted-mcp#data-residency-regions) 改用工作區對應的端點。

| Agent | 檢查與註冊 | 🖐️ OAuth 登入 |
|---|---|---|
| Claude Code | `claude mcp list`。用 `claude mcp add --transport http --scope user elevenlabs https://api.elevenlabs.io/v1/mcp` 註冊全域設定。只在目前專案使用時將 `user` 改為 `local`。 | 在 Claude Code 聊天輸入 `/mcp`，選 `elevenlabs` 後驗證。 |
| Codex | `codex mcp list`。在 `~/.codex/config.toml` 加入 `[mcp_servers.elevenlabs]`，下一行填 `url = "https://api.elevenlabs.io/v1/mcp"`。 | 在互動終端機執行 `codex mcp login elevenlabs`。 |
| OpenCode | `opencode --version`、`opencode mcp list`。使用下方對應版本的寫法。 | 在互動終端機執行 `opencode mcp auth elevenlabs`。 |
| Antigravity 2.0 桌面 App | 開啟 Customizations → Installed → MCP Servers。用 **Copy Config File Path** 取得實際設定位置（通常是 `~/.gemini/config/mcp_config.json`），在 `mcpServers` 內合併 `"elevenlabs": {"serverUrl": "https://api.elevenlabs.io/v1/mcp"}`。 | 在同一頁按 `elevenlabs` 旁的 **Authenticate**，於瀏覽器授權後依畫面把授權碼貼回 App 的欄位。 |

   - **OpenCode V2** 可用 `opencode mcp add elevenlabs --global --url https://api.elevenlabs.io/v1/mcp`。如果 `mcp add --help` 的參數和這行不同，手動在 `~/.config/opencode/opencode.json` 或現用的 `opencode.jsonc` 裡把 `"elevenlabs": {"type": "remote", "url": "https://api.elevenlabs.io/v1/mcp"}` 加入 `mcp.servers`。
   - **OpenCode V1** 則在同一設定檔把 `"elevenlabs": {"type": "remote", "url": "https://api.elevenlabs.io/v1/mcp", "enabled": true}` 直接加到 `mcp` 底下。若使用專案範圍，改編輯目前專案的 `opencode.json` 或 `opencode.jsonc`。
   - **Windows CLI 路徑**。Claude Code 桌面版的 `claude` 若不在 PATH，可用 `Get-Process -Name claude* | Select-Object -ExpandProperty Path -Unique` 找執行中且隸屬 `claude-code` 資料夾的 `claude.exe`。Codex 桌面版可找 `~/.codex/.sandbox-bin/codex.exe`。用現有執行檔的完整路徑。
3. **🖐️ 授權**。請使用者親自在各 agent 開啟上述登入步驟，在 ElevenLabs 確認工作區與權限，再按授權。完成後恢復連線，工具未顯示時開新 session。若登入出現 client registration 錯誤，先檢查網址、客戶端版本與 OAuth CIMD 支援，再回報具體錯誤。
4. **不扣點驗收**。確認 `elevenlabs` 已連線且可取得工具清單。若已授權 ElevenAgents 讀取，從實際工具清單選「列出 ElevenAgents」做一項唯讀查詢，空清單也算成功。若唯讀查詢未授權，回報「工具清單已載入，唯讀查詢未實測」。驗收不生成音訊，也不建立 Flow 或改動工作區。
5. **依需求使用**。例如用使用者選定的聲音讀繁體中文旁白，或以描述生成音效。先用實際工具描述確認適用的模型、生成份數與格式。需要交付檔案時，把 MCP 回傳的成品存到專案 `output/elevenlabs/`，或交付工具提供的 Flow 連結。簽名下載網址會過期，連結過期時重新取得既有成品連結。

## 安全規則

- 帳號登入與授權由使用者在瀏覽器完成，授權碼只輸入對應 App。帳密、憑證及帶簽名的成品網址只用於當次操作，勿寫入 repo。
- 語音、音效、轉錄等用量可能扣工作區點數。送出前說明操作、份數及可查到的成本。費用無法精確取得時，標明依模型、用量和方案計費。確認本次使用已獲授權後才送出。請先查既有任務或 Flow 的狀態，避免重送仍在處理的生成。
- 只傳送使用者允許上傳的素材。建立工作區資源前確認名稱與可見性，刪除前再次確認。執行 ElevenAgents 寫入工具前，依工具描述確認會存成草稿還是直接生效。對外發布須有本次明確授權。

## 復原

1. 移除註冊前確認 server 名和範圍。Claude Code 用 `claude mcp remove elevenlabs -s user`，專案範圍用 `-s local`。Codex 用 `codex mcp remove elevenlabs`。OpenCode 先用 `opencode mcp logout elevenlabs` 清除登入，再移除設定內的對應項目。Antigravity 從該 server 的 ⋮ 選 **Delete**，或移除對應設定項目。
2. 若要撤銷工作區授權，請使用者到 ElevenLabs 帳號設定撤銷對應連線。回到同一 agent 確認該 server 已移除，再按原範圍註冊。

## 回報

逐一列出 agent、設定範圍、是否授權、工具清單與唯讀驗收結果。若有生成，列出實際成品、用量及檔案路徑。標示仍需使用者完成的授權或尚未驗證的項目。
