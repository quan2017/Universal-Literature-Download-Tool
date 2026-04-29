# Universal Literature Download Tool

[![Python Version](https://img.shields.io/badge/python-3.7%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![PubMed](https://img.shields.io/badge/API-PubMed-orange)](https://pubmed.ncbi.nlm.nih.gov/)

A powerful and user-friendly tool for searching, filtering, downloading, and analyzing scientific literature from PubMed.

## ✨ Features

- 🔍 **Smart Search**: Support all PubMed search rules with customizable complex queries
- 🎯 **Flexible Filtering**: Filter by article type (Research Article/Review) and year range
- 📊 **Data Export**: Automatically save search results to Excel with complete literature information
- 📈 **Impact Factor Matching**: Auto-match journal Impact Factor (IF) and ranking
- 📝 **Abstract Retrieval**: Batch fetch literature abstracts with PubMed API rate limiting consideration
- 📋 **Comprehensive Logging**: Debug and error logs for easy troubleshooting
- ⚡ **Performance Optimized**: Batch processing, rate control, session reuse, and more

## 📸 Screenshots

*Add screenshots here if available*

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Windows/Linux/macOS

### Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/Universal-Literature-Download-Tool.git
cd Universal-Literature-Download-Tool
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Prepare journal IF data:
   - Ensure `Journal IF_Rank_Fixed.xlsx` exists in the project root directory
   - The file should contain columns: Journal, IF, Rank

### Usage

Run the program:
```bash
python main.py
```

Or on Windows, double-click `run.bat`

## 📖 Usage Guide

### Step-by-Step Workflow

1. **Enter Search Keywords**
   - Support all PubMed search rules
   - Examples: "cancer AND therapy", "diabetes[Title]"

2. **Select Filter Criteria**
   - Article Type: Research Article / Review (multiple selection allowed)
   - Year Range: Start year - End year

3. **View Search Results**
   - Display the number of found articles
   - Press Enter to confirm

4. **Save Results**
   - Choose whether to save to Excel
   - Auto-generated filename: `Download_YYYYMMDD_HHMMSS.xlsx`

5. **Auto-match IF and Rank**
   - Program automatically matches journal impact factors and rankings
   - New IF and Rank columns added to Excel

6. **Get Abstracts (Optional)**
   - Choose whether to fetch literature abstracts
   - Batch retrieval from PubMed considering API concurrency limits

7. **Continue or Exit**
   - Start a new search or exit the program

## 📁 Project Structure

```
Universal Literature Download Tool/
├── main.py                 # Main program entry point
├── config.py              # Configuration settings
├── logger_config.py       # Logging system configuration
├── pubmed_search.py       # PubMed search module
├── excel_processor.py     # Excel data processing module
├── user_interface.py      # User interface module
├── performance.py         # Performance monitoring utilities
├── build_exe.py          # PyInstaller build script
├── requirements.txt       # Python dependencies
├── run.bat               # Windows quick launch script
├── Journal IF_Rank_Fixed.xlsx  # Journal IF data file
├── logs/                  # Log files directory
│   ├── debug_*.log       # Debug logs
│   └── error_*.log       # Error logs
├── output/               # Output directory
│   └── Download_*.xlsx   # Downloaded literature data
└── data/                 # Data directory
```

## 📊 Output File Format

Generated Excel files contain two worksheets:

### Worksheet 1: Search Results
- Serial Number
- Title
- Publication Year
- Publication Month
- Journal
- DOI
- PubMed Link
- IF (Impact Factor)
- Rank
- Abstract (if retrieved)

### Worksheet 2: Search Information
- Search Keywords
- Article Type
- Start Year
- End Year
- Search Date
- Number of Results

## 🔧 Configuration

All configuration settings are centralized in `config.py`:

- API endpoints
- Rate limiting parameters
- Batch sizes
- Timeout settings
- File paths

## 📝 Logging System

The program automatically generates two types of log files:

### Debug Logs (debug_*.log)
- Detailed runtime information
- API requests and data processing steps
- For development and debugging

### Error Logs (error_*.log)
- Only errors and exceptions
- Complete stack traces
- For problem diagnosis

Log files are located in the `logs/` directory with timestamp-based naming.

## ⚡ Performance Optimization

1. **Session Reuse**: Use requests.Session to reduce connection overhead
2. **Batch Processing**: Fetch article information and abstracts in batches
3. **Rate Control**: Comply with PubMed API limits to avoid blocking
4. **Concurrency Limits**: Abstract retrieval uses batch strategy
5. **Data Caching**: Reduce redundant API calls
6. **Memory Optimization**: Efficient data handling with pandas

## ⚠️ Important Notes

1. **PubMed API Limits**: 
   - Maximum 3 requests per second
   - Avoid fetching too many abstracts at once

2. **Network Requirements**: 
   - Access to PubMed API required
   - Stable network connection recommended

3. **Journal IF Data**: 
   - Ensure correct format of Journal IF file
   - Journal names must match PubMed returns

4. **Memory Usage**: 
   - Monitor memory for large datasets
   - Process in batches for大规模 searches

## 🐛 Troubleshooting

### Issue 1: Cannot connect to PubMed
- Check network connection
- Verify firewall settings
- Try using a proxy

### Issue 2: IF matching fails
- Check if Journal IF file exists
- Verify file format is correct
- Check error logs for details

### Issue 3: Abstract retrieval is slow
- This is normal due to PubMed API limits
- Adjust ABSTRACT_BATCH_SIZE in config.py if needed

## 🏗️ Building Executable

To create a standalone executable:

```bash
python build_exe.py
```

The executable will be created in the `dist/` directory.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [PubMed](https://pubmed.ncbi.nlm.nih.gov/) for providing the API
- All contributors who have helped improve this tool

## 📧 Contact

For questions or suggestions, please check the log files for detailed error information or open an issue on GitHub.

---

**Note**: This tool is for educational and research purposes only.
