# QR Master - QR Code Generator & Scanner

A professional, feature-rich QR Code Generator and Scanner application built with Python and Tkinter. Generate, scan, and manage QR codes with a modern dark-themed GUI.

## Features

### QR Code Generation
- Generate QR codes from text, URLs, emails, and phone numbers
- Multiple QR code styles (square, rounded, circle)
- Real-time preview before saving
- Automatic format validation
- Save as PNG images

### QR Code Scanning
- Scan from image files (PNG, JPG, BMP)
- Real-time webcam scanning
- Automatic QR code detection
- Copy scanned content to clipboard
- Auto-open URLs in browser

### History & Database
- Complete activity history with SQLite
- Search and filter records
- Export history to CSV
- Delete individual or all records
- Track generation and scanning statistics

### Dashboard
- Real-time statistics
- Total QR codes generated
- Total QR codes scanned
- Recent activity feed
- Quick overview of all activities

### User Interface
- Modern dark theme with cyan accent
- Intuitive sidebar navigation
- Responsive layout
- Professional design
- 5 main pages: Dashboard, Generate, Scan, History, About

## Project Structure

```
QR_Master/
├── main.py                 # Main GUI application
├── database.py             # SQLite database management
├── qr_generator.py         # QR code generation logic
├── qr_scanner.py           # QR code scanning logic
├── requirements.txt        # Python dependencies
├── database/
│   └── qr_history.db      # SQLite database (auto-created)
├── generated_qr/          # Directory for saved QR codes
└── README.md              # This file
```

## Requirements

- Python 3.8 or higher
- tkinter (usually included with Python)
- Webcam support (for camera scanning)
- 100MB free disk space

## Installation

### Step 1: Clone/Download the Project

```bash
# Download and extract the project files
cd QR_Master
```

### Step 2: Create Virtual Environment (Optional but Recommended)

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** For Windows users, if you encounter issues with OpenCV, you may need to install Visual C++ Redistributables.

### Step 4: Run the Application

```bash
python main.py
```

## Usage Guide

### Dashboard
- **Overview:** View statistics and recent activities
- **Statistics:** Total generated, scanned, and overall activities
- **Recent Activities:** Last 5 activities displayed with timestamps

### Generate QR Code
1. Select data type (Text, URL, Email, Phone)
2. Enter data in the text area
3. Choose QR style (Square, Rounded, Circle)
4. Click "Generate QR Code" to create preview
5. Click "Save QR Code" to save to file

**Supported Formats:**
- **Text:** Any plain text
- **URL:** `https://example.com` or `example.com`
- **Email:** `user@example.com`
- **Phone:** `+1-234-567-8900` or similar formats

### Scan QR Code
1. Click "Scan from File" to select an image file
   - Supports PNG, JPG, JPEG, BMP formats
   - Automatically detects and decodes QR codes

2. Click "Scan from Webcam" to use your camera
   - Point QR code at camera
   - Application automatically detects and decodes

3. Use action buttons:
   - **Copy to Clipboard:** Copy scanned content
   - **Open URL:** Open URL in default browser (for URL scans)
   - **Clear:** Clear the result area

### History
- **View:** All generated and scanned QR codes with timestamps
- **Search:** Find specific entries by content
- **Delete:** Remove individual records
- **Clear All:** Delete entire history (cannot be undone)
- **Export CSV:** Save history to CSV file for external use

### Database Structure

The SQLite database stores:
- **ID:** Unique record identifier
- **Date & Time:** When the QR was generated or scanned
- **Content:** The actual QR code data
- **Action Type:** "Generated" or "Scanned"
- **File Path:** Path to saved QR code (for generated codes)

## Keyboard Shortcuts

Coming in v2.0 - Currently use the GUI buttons

## Troubleshooting

### Issue: "No module named 'qrcode'"
**Solution:** Make sure you've installed requirements:
```bash
pip install -r requirements.txt
```

### Issue: Webcam not working
**Solution:**
1. Check if camera is properly connected
2. Ensure no other application is using the camera
3. Grant camera permissions if using macOS
4. Try restarting the application

### Issue: Database file is locked
**Solution:**
1. Close all instances of the application
2. Delete `database/qr_history.db`
3. Restart the application (database will be recreated)

### Issue: ImportError on pyzbar
**Solution:**
1. On Windows: Install from: `pip install pyzbar --only-binary :all:`
2. On macOS: `brew install zbar` then `pip install pyzbar`
3. On Linux: `sudo apt-get install libzbar0` then `pip install pyzbar`

### Issue: tkinter not found
**Solution:**
- **Ubuntu/Debian:** `sudo apt-get install python3-tk`
- **Fedora:** `sudo dnf install python3-tkinter`
- **macOS:** Usually included with Python installation
- **Windows:** Included with Python installer

## File Management

### Generated QR Codes
- Default save location: `generated_qr/` folder
- Format: PNG with optional custom naming
- Can be saved anywhere on your system

### Database
- Location: `database/qr_history.db`
- Auto-created on first run
- Stores all history and statistics
- Safe to backup or move

## Advanced Usage

### Command-line Database Access

```python
from database import DatabaseManager

# Initialize
db = DatabaseManager()

# Get statistics
stats = db.get_statistics()
print(f"Generated: {stats['total_generated']}")
print(f"Scanned: {stats['total_scanned']}")

# Add record manually
db.add_record("https://example.com", "Generated", "/path/to/qr.png")

# Search
results = db.search_records("example")
for record in results:
    print(record)

# Export
db.export_to_csv("backup.csv")
```

### Programmatic QR Generation

```python
from qr_generator import QRCodeGenerator

# Initialize
generator = QRCodeGenerator()

# Generate basic QR
qr_image = generator.generate_qr("https://example.com")

# Generate styled QR
qr_image = generator.generate_qr_styled("https://example.com", style="rounded")

# Validate data
is_valid_email = generator.validate_email("user@example.com")
is_valid_url = generator.validate_url("https://example.com")

# Save
generator.save_qr_code(qr_image, "my_qr.png")
```

### Programmatic QR Scanning

```python
from qr_scanner import QRCodeScanner

# Initialize
scanner = QRCodeScanner()

# Scan image
data = scanner.scan_image("path/to/image.png")

# Scan from webcam
result = scanner.scan_webcam_direct()
if result:
    qr_data, frame_image = result
    print(f"Scanned: {qr_data}")

# Check data type
data_type = scanner.get_data_type(qr_data)
print(f"Data type: {data_type}")
```

## Performance Tips

1. **Database:** For large histories (10,000+ records), consider archiving old data
2. **QR Size:** Larger data = more complex QR code, plan accordingly
3. **Webcam:** Good lighting improves scanning success
4. **Export:** CSV export is fast even with large databases

## System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Python | 3.8 | 3.10+ |
| RAM | 256MB | 512MB+ |
| Disk Space | 100MB | 500MB+ |
| Display | 1024x600 | 1920x1080+ |

## Security Notes

- **Local Storage:** All data stored locally in SQLite
- **Privacy:** No data transmitted externally
- **Backups:** Regularly backup `database/qr_history.db`
- **Cleanup:** Periodically clear old entries from history

## API Documentation

### DatabaseManager

```python
class DatabaseManager:
    def __init__(self, db_path: str = "database/qr_history.db")
    def add_record(self, content: str, action_type: str, file_path: Optional[str]) -> int
    def get_all_records(self) -> List[Tuple]
    def get_statistics(self) -> dict
    def delete_record(self, record_id: int) -> bool
    def clear_all_records(self) -> bool
    def export_to_csv(self, file_path: str) -> bool
    def search_records(self, query: str) -> List[Tuple]
```

### QRCodeGenerator

```python
class QRCodeGenerator:
    def generate_qr(self, data: str, size: int = 10, border: int = 4) -> Optional[Image.Image]
    def generate_qr_styled(self, data: str, style: str = "square", ...) -> Optional[Image.Image]
    def save_qr_code(self, image: Image.Image, file_path: str) -> bool
    def get_qr_size_info(self, data: str) -> dict
    @staticmethod
    def validate_url(url: str) -> bool
    @staticmethod
    def validate_email(email: str) -> bool
    @staticmethod
    def validate_phone(phone: str) -> bool
```

### QRCodeScanner

```python
class QRCodeScanner:
    def scan_image(self, image_path: str) -> Optional[str]
    def scan_image_pil(self, pil_image: Image.Image) -> Optional[str]
    def start_webcam_scan(self, callback=None, timeout: int = 0) -> Optional[str]
    def scan_webcam_direct(self) -> Optional[Tuple[str, Image.Image]]
    def stop_webcam_scan(self) -> None
    def scan_with_visual_feedback(self, draw_boxes: bool = True) -> Optional[Tuple]
    @staticmethod
    def get_data_type(data: str) -> str
```

## Contributing

Contributions are welcome! Areas for improvement:
- Batch QR code generation
- Custom branding/logos in QR codes
- Multiple language support
- Advanced filtering in history
- Performance optimizations

## Future Roadmap (v2.0)

- [ ] Keyboard shortcuts
- [ ] Dark/Light theme toggle
- [ ] Batch QR generation
- [ ] Cloud backup option
- [ ] Mobile app companion
- [ ] Advanced QR customization
- [ ] Multi-language support
- [ ] Hardware acceleration
- [ ] Plugin system
- [ ] Advanced analytics

## License

This project is provided as-is for educational and commercial use.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Verify all dependencies are installed correctly
3. Ensure Python version is 3.8+
4. Check for file permissions in working directory

## Credits

Built with:
- **Python 3.8+**
- **Tkinter** - GUI Framework
- **qrcode** - QR code generation
- **pyzbar** - QR code scanning
- **OpenCV** - Image processing
- **Pillow** - Image manipulation
- **SQLite3** - Database

## Changelog

### v1.0.0 (Initial Release)
- QR code generation with multiple styles
- Image and webcam scanning
- Complete history tracking
- CSV export functionality
- Modern dark theme UI
- Dashboard with statistics
- Search and filter capabilities
- Copy to clipboard
- Auto-open URLs

---

**Enjoy QR Master!** 🚀

For the latest updates and information, keep this README handy while using the application.