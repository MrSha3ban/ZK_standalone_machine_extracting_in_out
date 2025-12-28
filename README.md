ZKTeco Attendance Extractor
A modern desktop application built with Python to connect to ZKTeco biometric devices via TCP/IP. It allows users to retrieve attendance logs, filter them by date, and export a processed "Check-in/Check-out" report directly to an Excel file.

🚀 Features
Modern GUI: Built with CustomTkinter for a sleek, responsive dark/light mode interface.

Live Connection: Connects directly to the device using its IP address.

Date Filtering: Specify a start and end date to pull only the records you need.

Data Processing: Automatically calculates the First Punch (Check-in) and Last Punch (Check-out) for every employee per day.

Data Preview: View the last 10 logs directly in the app before exporting.

Excel Export: Save the processed report as an .xlsx file for easy payroll integration.

Multi-threaded: The UI remains responsive while the app communicates with the device.

🛠️ Prerequisites
Before running the application, ensure you have Python installed and the biometric device is accessible over your local network.

Required Libraries
You will need to install the following dependencies:

```Bash

pip install pandas pyzk customtkinter openpyxl
```
pandas: For data manipulation and Excel export.

pyzk: The library used to communicate with ZKTeco machines.

customtkinter: For the modern user interface.

openpyxl: Required by pandas to write Excel files.

💻 How to Use
Connect to Network: Ensure your PC is on the same network as the ZKTeco device.

Launch the App:

Bash

python attendance_app.py
Enter IP Address: Type the IP address of your ZKTeco machine (Default is set to 192.168.1.201).

Set Date Range: Enter the start and end dates in YYYY-MM-DD format.

Fetch Data: Click "ابدأ عملية سحب البيانات" (Start Data Extraction).

Preview & Save: * A preview of the logs will appear in the text box.

A file dialog will open—choose where you want to save your Excel report.

📊 Output Format
The exported Excel file will contain the following columns:

الموظف (Employee ID): The unique ID assigned on the device.

التاريخ (Date): The date of the attendance.

أول بصمة (First Punch): The earliest log found for that user on that day (Check-in).

آخر بصمة (Last Punch): The latest log found for that user on that day (Check-out).

⚠️ Important Notes
Connection Timeout: The app has a 5-second timeout. If it fails to connect, check your network cables and ensure the IP address is correct.

Port: The application uses the default ZKTeco port 4370.

Device State: The app temporarily disables the device while downloading data to prevent data corruption, then re-enables it automatically.

📝 License
This project is open-source. Feel free to modify and adapt it to your specific HR requirements.
