# Group 16 · Section 3 | UNO Online

โปรเจกต์กลุ่มสำหรับทดลองการสื่อสารแบบเรียลไทม์ผ่าน WebSocket ผู้เล่นใช้รหัสห้องเดียวกันเพื่อเข้าล็อบบี้ เริ่มเกมเมื่อมีผู้เล่นอย่างน้อยสองคน แล้วเล่นไพ่และส่งข้อความในห้องผ่านเบราว์เซอร์

| ส่วน | หน้าที่ |
| --- | --- |
| [client/](client/) | หน้าเข้าห้อง ล็อบบี้ โต๊ะเกม และแชตด้วย Vue 3, Vue Router และ Vite |
| [server/main.py](server/main.py) | FastAPI จัดการห้อง ผู้เล่น ไพ่ เทิร์น และการส่งสถานะเกมผ่าน WebSocket |

## ติดตั้งและรันบน Windows

เตรียม Python 3 และ Node.js ที่รองรับ Vite 7 เช่น Node.js 22.12 ขึ้นไป แล้วเปิด PowerShell

```powershell
git clone https://github.com/chanthawat2018-17/Group16_Sec3_Code.git
Set-Location Group16_Sec3_Code
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install fastapi "uvicorn[standard]"
npm ci
npm --prefix client ci
```

สำหรับการรันทั้งสองส่วนบนเครื่องเดียวกัน ให้แก้ค่า `server.proxy['/ws'].target` ใน [client/vite.config.js](client/vite.config.js) เป็น `ws://127.0.0.1:8000` ค่าเดิมในไฟล์เป็นที่อยู่ LAN ของเครื่องที่ใช้พัฒนา

เปิดสองหน้าต่างที่รากโปรเจกต์ หน้าต่างแรกเริ่มเซิร์ฟเวอร์เกม

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir server --host 127.0.0.1 --port 8000
```

อีกหน้าต่างเริ่มหน้าเว็บ

```powershell
npm --prefix client run dev
```

เปิด `http://localhost:4173` จากสองหน้าต่างเบราว์เซอร์ กรอกชื่อผู้เล่นคนละชื่อและใช้รหัสห้องเดียวกัน จากนั้นกด **Join Game** และเริ่มเกมเมื่อผู้เล่นเข้าครบ

ถ้ารัน frontend กับ backend คนละเครื่องใน LAN ให้ตั้ง proxy ให้ชี้ไปยัง IP ของเครื่อง backend แล้วเริ่ม Uvicorn โดยเปลี่ยน `--host` เป็น `0.0.0.0`
