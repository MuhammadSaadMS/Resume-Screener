# Resume Screener Frontend

React-based web interface for the AI-Powered Resume Screener.

## 🚀 Quick Start

### Method 1: Automated Setup (Recommended)

From the **project root** directory:

```bash
# Run setup (first time only)
setup_all.bat

# Start both backend and frontend
start.bat
```

Then open: http://localhost:3000

### Method 2: Manual Setup

```bash
# Install dependencies
npm install

# Start development server
npm start
```

**Note:** Backend must be running on port 5001

## 🎨 Features

- **Drag & Drop File Upload**: Easy resume submission
- **Single Resume Screening**: Detailed analysis with match score
- **Batch Processing**: Screen multiple resumes at once
- **Real-time Results**: Instant feedback with visual scoring
- **Responsive Design**: Works on desktop and mobile
- **Modern UI**: Beautiful gradient interface with smooth animations

## 📱 Interface

### Single Resume Tab
- Upload one resume (PDF or TXT)
- Enter job description
- Get match score and detailed feedback
- View resume preview

### Batch Screening Tab
- Upload multiple resumes
- Screen all against same job description
- View ranked results
- See summary statistics

## 🛠️ Built With

- **React 18**: UI framework
- **Axios**: HTTP client for API calls
- **React Dropzone**: File upload handling
- **React Icons**: Icon library

## 📝 Available Scripts

### `npm start`
Runs the app in development mode at http://localhost:3000

### `npm run build`
Builds the app for production to the `build` folder

### `npm test`
Launches the test runner

## 🔌 API Integration

The frontend connects to Flask backend on `http://localhost:5001`

Endpoints used:
- `GET /health` - Health check
- `POST /api/screen-resume` - Single resume screening
- `POST /api/batch-screen` - Batch screening

## ⚙️ Configuration

Backend URL is configured via proxy in `package.json`:
```json
"proxy": "http://localhost:5001"
```

To change backend URL, update this value.

## 📂 Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── ResumeUploader.js
│   │   ├── ResumeUploader.css
│   │   ├── BatchScreener.js
│   │   ├── BatchScreener.css
│   │   ├── Results.js
│   │   └── Results.css
│   ├── App.js
│   ├── App.css
│   ├── index.js
│   └── index.css
└── package.json
```

## 🐛 Troubleshooting

### Port 3000 already in use
```bash
set PORT=3001
npm start
```

### API calls failing
- Ensure backend is running on port 5001
- Check http://localhost:5001/health
- Check browser console (F12) for errors

### Dependencies not installing
```bash
# Delete node_modules and reinstall
rmdir /s /q node_modules
npm install
```

## 📄 License

MIT
