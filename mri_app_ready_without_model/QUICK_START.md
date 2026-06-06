# ⚡ Quick Start Guide

## 🚀 Fastest Way to Run the Application

### Method 1: Using Batch Files (Easiest - Windows)

1. **Double-click** `mri_app\backend\start_backend.bat`
   - This starts the backend server
   - Keep this window open!

2. **Double-click** `mri_app\frontend\start_frontend.bat` (in a new window)
   - This starts the frontend server
   - Keep this window open!

3. **Open browser** and go to: http://localhost:5173

---

### Method 2: Manual Commands

**Open Terminal 1 (Backend):**
```powershell
cd "mri_app_ready_without_model\mri_app\backend"
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

**Open Terminal 2 (Frontend):**
```powershell
cd "mri_app_ready_without_model\mri_app\frontend"
npm run dev
```

---

## ✅ Verify Everything is Running

- **Backend:** http://localhost:8000 (should show API message)
- **Frontend:** http://localhost:5173 (should show login page)
- **API Docs:** http://localhost:8000/docs (interactive API documentation)

---

## 🎯 First Steps

1. Register a new account at http://localhost:5173
2. Login with your credentials
3. Go to "Scan Analysis" to upload a brain MRI
4. View results with graphs and recommendations!

---

## 🛑 To Stop

Press `Ctrl+C` in both terminal windows.

