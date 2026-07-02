# ShareURL

[English](README.md) · **繁體中文**

ShareURL 是一個 Windows 小工具，讓你把電腦上執行的網頁服務（例如 **AI 拍貼機**）
變成一個公開的 HTTPS 網址分享給任何人 —— **不用申請帳號、不用網域、不用設定路由器**。

背後使用 Cloudflare 官方的 `cloudflared` Quick Tunnel（`trycloudflare.com`）：
由 Cloudflare 在邊緣節點處理 HTTPS，訪客只要用手機掃 QR Code，或開啟
`https://…trycloudflare.com` 網址就能連上。

![ShareURL 主畫面](assets/screenshot-sharing.png)

## 快速上手

1. 先啟動你要分享的本機服務（AI 拍貼機預設在連接埠 **8080**，若不同可在「設定」中修改）。
2. 開啟 **ShareURL.exe**，按下大大的 **「開始分享」** 按鈕。
3. 幾秒後畫面會出現：
   - 公開網址（例如 `https://amber-panda-delta.trycloudflare.com`），可按「複製」
   - 大型 QR Code，讓訪客直接掃描
4. 不用時按 **「停止分享」** 即可。

## ⚠️ 重要：網址每次都會變

- 分享網址只在「分享進行中」有效。
- **每次重新開始分享，都會拿到一個全新的網址，舊網址會永久失效。**
  這是免費 Cloudflare Quick Tunnel 的特性。
- 若連線中斷，ShareURL 會自動重新連線、取得新網址、重新產生 QR Code；
  若你有設定 ntfy 通知，也會把新網址推播到手機。重試之間會採用遞增等待
  （2 秒 → 4 秒 → … → 60 秒），離線時才不會一直重試佔用網路。

## 功能特色

- **即時狀態** —— 通道狀態顯示「已停止 / 連線中 / 分享中」與運作時間；
  另一個標籤顯示本機服務目前是否可連上。
- **本機服務警告** —— 若設定的連接埠上沒有服務在監聽，會顯示提示橫幅，
  告訴你訪客目前還打不開網頁。每 15 秒自動重新檢查一次。
- **自動判斷 HTTP / HTTPS** —— ShareURL 會偵測本機服務使用的是純 HTTP
  還是 HTTPS（含自簽憑證），並正確地把通道指向它。拍貼機（HTTPS）與
  ComfyUI 之類的服務（HTTP）都能正常運作。
- **ntfy 手機通知（選用）** —— 見下方說明。
- **中英文切換** —— 用 🌐 按鈕即可把整個介面在繁體中文與 English 之間切換，
  而且會記住你的選擇。
- **系統匣** —— 關閉視窗會縮小到系統匣。點一下匣圖示可重新開啟視窗；
  在圖示上按右鍵可以複製網址、開始／停止分享，或完全結束程式。
- **事件記錄** —— 視窗下方的記錄面板（以及程式旁的 `shareurl.log` 檔案）
  會記錄每一次啟動、網址、重新連線與錯誤。

## ntfy 手機通知（選用）

在「設定」中填入你的 ntfy 主題網址（例如 `https://ntfy.sh/my-secret-topic`）。
每次取得新網址時，ShareURL 就會推播到手機 —— 點通知即可直接開啟網址。
請先在手機安裝 [ntfy App](https://ntfy.sh/) 並訂閱同一個主題。
可用「設定」中的 **測試** 按鈕確認是否成功。

## 設定

從主畫面開啟「設定」（不需要手動編輯任何 JSON）：

- **本機連接埠** —— 你的服務監聽的連接埠（預設 8080）。
- **ntfy 通知網址** —— 選填；必須以 `http://` 或 `https://` 開頭。
- **程式啟動時自動分享** —— 開啟程式時自動開始分享。
- **啟動時最小化** —— 啟動後直接縮到系統匣。
- **開機自動啟動** —— Windows 開機時自動啟動 ShareURL。

若在分享進行中變更連接埠，程式會提示你重新啟動通道，變更才會生效。

## cloudflared.exe

ShareURL 需要 Cloudflare 官方的 `cloudflared.exe`，一般情況下
**已內建在 ShareURL.exe 裡**。若程式顯示找不到 cloudflared，請到官方下載頁
下載 **Windows (64-bit)** 版本：

> https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/

將檔案改名為 `cloudflared.exe`，放在 `ShareURL.exe` 旁邊的同一個資料夾即可。

## ShareURL 不會做的事

- 不需要帳號、登入、網域或 Cloudflare API 金鑰。
- 不會執行被分享的網頁服務本身 —— 它只負責建立通道。

---

## 開發者：從原始碼建置

```bat
pip install -r requirements.txt pyinstaller
python tools\make_icon.py            :: 產生 assets\icon.ico（選用）
copy <下載的 cloudflared.exe> .       :: 放到專案根目錄以便打包進 exe
pyinstaller ShareURL.spec            :: 產出 dist\ShareURL.exe
```

開發模式直接執行（不需打包）：`python main.py`

### 專案結構

| 路徑 | 用途 |
| --- | --- |
| `main.py` | 程式進入點 |
| `shareurl/tunnel.py` | cloudflared 子程序、網址解析、自動重連監控 |
| `shareurl/main_window.py` | 無邊框主視窗、系統匣、介面與通道的整合 |
| `shareurl/settings_page.py` | 視窗內建的設定頁面 |
| `shareurl/theme.py` | 深色／橘色配色與 Qt 樣式表 |
| `shareurl/widgets.py` | 自訂元件（開關、狀態點、載入圈、標題列） |
| `shareurl/strings.py` | 中／英文字串對照表 |
| `shareurl/config.py` | 設定 JSON 儲存 |
| `shareurl/ntfy.py` | ntfy 推播通知 |
| `shareurl/qrmake.py` | QR Code 產生 |
| `ShareURL.spec` | PyInstaller 打包設定 |
