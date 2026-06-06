# Diabetes Prediction Feature - Setup Guide

## ✅ What's Been Added

1. **Backend:**
   - `/predict/diabetes` endpoint
   - Diabetes model trained and saved
   - Model loads automatically on server start

2. **Frontend:**
   - Diabetes Prediction page component
   - Added to navigation sidebar
   - Route configured in App.jsx

## 🔍 Troubleshooting: Can't See Diabetes Prediction Page

### Step 1: Check if Frontend is Running
```powershell
cd mri_app_ready_without_model\mri_app\frontend
npm run dev
```

### Step 2: Check if Backend is Running
```powershell
cd mri_app_ready_without_model\mri_app\backend
python -m uvicorn app:app --reload --port 8000
```

### Step 3: Verify You're Logged In
- The Diabetes Prediction page is protected
- You must be logged in to see it
- If not logged in, go to `/login` first

### Step 4: Check Browser Console
1. Open browser DevTools (F12)
2. Go to Console tab
3. Look for any errors
4. You should see "Diabetes Prediction page loaded!" when you navigate to the page

### Step 5: Check Navigation Sidebar
- Look for "Diabetes Prediction" menu item in the sidebar
- It should be between "Scan Analysis" and "Doctors"
- Click on it to navigate to `/diabetes`

### Step 6: Direct URL Access
Try navigating directly to:
```
http://localhost:5173/diabetes
```
(Replace 5173 with your frontend port if different)

### Step 7: Hard Refresh
- Press `Ctrl + Shift + R` (Windows/Linux)
- Or `Cmd + Shift + R` (Mac)
- This clears browser cache

## 📋 Quick Checklist

- [ ] Backend server is running
- [ ] Frontend server is running
- [ ] You are logged in
- [ ] No errors in browser console
- [ ] Navigation menu shows "Diabetes Prediction"
- [ ] Direct URL `/diabetes` works

## 🐛 Common Issues

### Issue: Menu item not visible
**Solution:** Check if `Activity` icon is imported in Layout.jsx (it should be)

### Issue: Page shows blank
**Solution:** Check browser console for JavaScript errors

### Issue: Route not found
**Solution:** Verify route is in App.jsx: `<Route path="diabetes" element={<DiabetesPrediction />} />`

### Issue: 404 error
**Solution:** Make sure you're logged in (protected route)

## 📞 Still Not Working?

1. Check if all files are saved
2. Restart both frontend and backend servers
3. Clear browser cache completely
4. Check browser console for specific error messages
5. Verify the route path matches exactly: `/diabetes`

