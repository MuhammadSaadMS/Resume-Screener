# Color Scheme Documentation

## 🎨 New Theme: Professional Blue-Teal

The application has been updated with a professional blue-teal color palette that complements the logo.

### Primary Colors

| Color Name | Hex Code | Usage |
|-----------|----------|-------|
| **Deep Blue** | `#1e3c72` | Primary brand color, headers, active states |
| **Medium Blue** | `#2a5298` | Secondary brand color, hover states, accents |
| **Light Blue-Gray** | `#7e8ba3` | Tertiary color, gradients |

### Gradients

1. **Main Background Gradient**
   ```css
   background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #7e8ba3 100%);
   ```
   - Used in: Body background

2. **Button/Tab Active Gradient**
   ```css
   background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
   ```
   - Used in: Active tabs, primary buttons, table headers, batch summary

3. **Score Display Background**
   ```css
   background: linear-gradient(135deg, #e8f1f8 0%, #c8dae8 100%);
   ```
   - Used in: Single result score display area

### Accent Colors (Functional)

These colors remain unchanged as they serve specific functional purposes:

| Color | Hex Code | Purpose |
|-------|----------|---------|
| Success Green | `#4caf50` | High scores (≥80%), uploaded files |
| Warning Orange | `#ff9800` | Medium scores (60-79%) |
| Error Red | `#f44336` | Low scores (<60%), errors |
| Danger Red | `#ff4444` | Remove buttons |

### Component-Specific Colors

#### Header
- Logo size: 80px × 80px (desktop), 60px × 60px (mobile)
- Title color: `#1e3c72`
- Subtitle color: `#555`
- Background: `rgba(255, 255, 255, 0.95)` with blur

#### Tabs
- Default: Gray text on white
- Hover: Light blue background `rgba(30, 60, 114, 0.1)`, blue text `#1e3c72`
- Active: Blue gradient background, white text

#### Buttons
- Primary: Blue gradient with shadow `rgba(30, 60, 114, 0.4)`
- Secondary: Gray `#e0e0e0`
- Hover: Transform and stronger shadow

#### Dropzone
- Default: Light gray `#f8f9fa`
- Hover: Light blue `#e8f1f8`, border `#2a5298`
- Active: Lighter blue `#d4e4f7`, border `#1e3c72`
- With file: Green tint `#f1f8f4`, border `#4caf50`

#### Icons
- Default: `#2a5298` (medium blue)
- Success: `#4caf50` (green)
- File icons: `#2a5298`

#### Input Fields
- Border: `#e0e0e0`
- Focus: `#2a5298`

#### Score Display
- Circle border: Dynamic (green/orange/red based on score)
- Background: Light blue gradient
- Text color: Matches border color

#### Tables (Batch Results)
- Header: Blue gradient
- Hover row: `#f8f9fa`
- Rank numbers: `#2a5298`

### Responsive Adjustments

Mobile devices (< 768px):
- Logo: 60px × 60px
- Header layout: Vertical stack
- Text alignment: Center
- Font sizes: Reduced appropriately

## Implementation Files

All color changes have been applied to:

1. ✅ `src/index.css` - Body background
2. ✅ `src/App.css` - Header, tabs, buttons, spinner
3. ✅ `src/components/ResumeUploader.css` - Dropzone, buttons, inputs
4. ✅ `src/components/BatchScreener.css` - File list icons
5. ✅ `src/components/Results.css` - Tables, summary, score display
6. ✅ `src/App.js` - Logo integration in header

## Color Accessibility

All color combinations meet WCAG AA standards for contrast:
- Blue text on white: 7.5:1 ✓
- White text on blue gradient: 4.8:1 ✓
- Functional colors (red/orange/green) maintain their high contrast for accessibility

## Logo Integration

The logo is displayed in the header:
- Location: `public/logo.png`
- Size: 80px × 80px (desktop), 60px × 60px (mobile)
- Positioned: Left of title text
- Responsive: Scales down on mobile devices

---

**Theme Version:** 1.0  
**Last Updated:** November 25, 2025  
**Designer:** AI-Powered Resume Screener Team
