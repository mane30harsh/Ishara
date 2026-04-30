# Installation Guide for Ishara

## Quick Start (Recommended)

### Option 1: Using the run script

```bash
chmod +x run.sh
./run.sh
```

This will automatically:
1. Create a virtual environment
2. Install dependencies
3. Validate datasets
4. Start the application

### Option 2: Manual Installation

```bash
# Install dependencies (use pip3 on macOS)
pip3 install -r requirements.txt

# Validate datasets (optional)
python3 scripts/validate_dataset.py

# Run the application
python3 -m ishara.app
```

Then open your browser to: **http://127.0.0.1:5000**

## Troubleshooting

### "pip: command not found" on macOS

Use `pip3` instead of `pip`:
```bash
pip3 install -r requirements.txt
```

### "python: command not found" on macOS

Use `python3` instead of `python`:
```bash
python3 -m ishara.app
```

### Permission Denied for run.sh

Make the script executable:
```bash
chmod +x run.sh
./run.sh
```

### Port 5000 Already in Use

Edit `ishara/app.py` and change the port:
```python
if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5001)  # Change to 5001
```

### Missing Dependencies

Install them manually:
```bash
pip3 install Flask Flask-SQLAlchemy Jinja2 Werkzeug gTTS pytest Pillow
```

## Verification

After installation, verify everything works:

```bash
# Run tests
python3 -m pytest tests/ -v

# Validate datasets
python3 scripts/validate_dataset.py

# Test startup
python3 test_startup.py
```

All should pass with ✅ indicators.

## System Requirements

- **Python**: 3.9+ (tested on 3.9.6)
- **OS**: macOS, Linux, or Windows
- **RAM**: 512MB minimum
- **Disk**: 50MB for application + dependencies

## Next Steps

Once installed and running:

1. Open http://127.0.0.1:5000 in your browser
2. Try a sample story from the "Browse Sample Stories" button
3. Generate signs and use the playback controls
4. Try the quiz mode to test your learning
5. Explore the admin panel to add your own content

For more details, see:
- **QUICKSTART.md** - Getting started guide
- **README.md** - Full documentation
- **ARCHITECTURE.md** - Technical details
