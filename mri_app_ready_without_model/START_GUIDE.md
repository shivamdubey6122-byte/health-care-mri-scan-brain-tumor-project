# 🚀 How to Run NEUROHEAL Application

Complete guide to start both frontend and backend servers.

## 📋 Prerequisites

- Python 3.8+ installed
- Node.js 16+ and npm installed
- All dependencies installed (see below)

---

## 🔧 Step 1: Install Dependencies

### Backend Dependencies
```powershell
cd mri_app_ready_without_model\mri_app\backend
pip install -r requirements.txt
```

### Frontend Dependencies
```powershell
cd mri_app_ready_without_model\mri_app\frontend
npm install
```

---

## 🖥️ Step 2: Start Backend Server

Open a **Terminal/PowerShell** window and run:

```powershell
cd mri_app_ready_without_model\mri_app\backend
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

**What to expect:**
- Server will start on `http://localhost:8000`
- You'll see model loading messages
- API will be available at `http://localhost:8000/docs`

**Keep this terminal window open!**

---

## 🎨 Step 3: Start Frontend Server

Open a **NEW Terminal/PowerShell** window and run:

```powershell
cd mri_app_ready_without_model\mri_app\frontend
npm run dev
```

**What to expect:**
- Frontend will start (usually on `http://localhost:5173`)
- Browser may auto-open
- Hot reload is enabled (changes auto-refresh)

**Keep this terminal window open too!**

---

## ✅ Step 4: Access the Application

1. **Frontend (Web App):** http://localhost:5173
2. **Backend API:** http://localhost:8000
3. **API Documentation:** http://localhost:8000/docs

---

## 🎯 Quick Start Commands

### Option 1: Manual (Recommended)
Run each server in separate terminals:

**Terminal 1 - Backend:**
```powershell
cd "mri_app_ready_without_model\mri_app\backend"
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd "mri_app_ready_without_model\mri_app\frontend"
npm run dev
```

### Option 2: Using Scripts (Windows)
You can create batch files to start both:

**start-backend.bat:**
```batch
cd mri_app_ready_without_model\mri_app\backend
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
pause
```

**start-frontend.bat:**
```batch
cd mri_app_ready_without_model\mri_app\frontend
npm run dev
pause
```

---

## 🔍 Verification

### Check Backend:
- Visit: http://localhost:8000/
- Should see: `{"message":"MRI Brain Tumor Binary Detection API running..."}`

### Check Frontend:
- Visit: http://localhost:5173
- Should see: Login page with NEUROHEAL logo

### Check API Docs:
- Visit: http://localhost:8000/docs
- Should see: Interactive API documentation

---

## 🐛 Troubleshooting

### Backend Issues:

**Port 8000 already in use:**
```powershell
# Use a different port
python -m uvicorn app:app --reload --port 8001
```

**Model not loading:**
- Check that `my_project_folder/brain_tumor_classifier.keras` exists
- Check backend terminal for error messages

**Module not found:**
```powershell
pip install -r requirements.txt
```

### Frontend Issues:

**Port 5173 already in use:**
- Vite will automatically use the next available port (5174, 5175, etc.)
- Check terminal for the actual port

**npm install errors:**
```powershell
# Clear cache and reinstall
npm cache clean --force
npm install
```

**CORS errors:**
- Make sure backend is running
- Check that backend CORS is enabled (it should be)

---

## 📱 Using the Application

1. **First Time:**
   - Go to http://localhost:5173
   - Click "Register" to create an account
   - Fill in your details and register

2. **Login:**
   - Use your registered email and password
   - You'll be redirected to the Dashboard

3. **Upload Scan:**
   - Go to "Scan Analysis" from sidebar
   - Upload a brain MRI image
   - View results with graphs and recommendations

4. **Explore Features:**
   - Dashboard: Overview of your scans
   - Doctors: Manage doctor records
   - Patients: Manage patient records
   - History: View all past scans
   - Profile: Edit your information
   - Settings: Customize preferences
   - About Us: Learn about the platform

---

## 🛑 Stopping the Servers

- **Backend:** Press `Ctrl+C` in the backend terminal
- **Frontend:** Press `Ctrl+C` in the frontend terminal

---

## 📝 Notes

- Both servers must be running simultaneously
- Backend must start first (to load the model)
- Frontend will automatically connect to backend on port 8000
- All data is stored locally in browser localStorage
- The trained model is automatically loaded when backend starts

---

## 🎉 You're All Set!

Once both servers are running, you can:
- ✅ Login/Register
- ✅ Upload brain MRI scans
- ✅ View predictions with graphs
- ✅ Manage doctors and patients
- ✅ View scan history
- ✅ And much more!

Happy scanning! 🧠

