import pandas as pd
from zk import ZK
import customtkinter as ctk
from tkinter import filedialog, messagebox
from datetime import datetime
import threading

# إعدادات المظهر العام
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class AttendanceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # إعدادات النافذة
        self.title("برنامج سحب بصمة ZKTeco")
        self.geometry("700x750")
        
        # --- العنوان الرئيسي ---
        self.label_title = ctk.CTkLabel(self, text="نظام إدارة أجهزة البصمة ZKTeco", font=("Arial", 22, "bold"))
        self.label_title.pack(pady=20)

        # --- قسم إعدادات الاتصال ---
        self.conn_frame = ctk.CTkFrame(self)
        self.conn_frame.pack(pady=10, padx=20, fill="x")

        self.label_ip = ctk.CTkLabel(self.conn_frame, text="عنوان الآي بي الخاص بالجهاز (IP Address):")
        self.label_ip.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        
        self.ip_entry = ctk.CTkEntry(self.conn_frame, width=200)
        self.ip_entry.insert(0, "192.168.1.201") 
        self.ip_entry.grid(row=0, column=1, padx=10, pady=5)

        # --- قسم التواريخ ---
        self.date_frame = ctk.CTkFrame(self)
        self.date_frame.pack(pady=10, padx=20, fill="x")

        self.label_start = ctk.CTkLabel(self.date_frame, text="تاريخ بداية التقرير (مثال 2025-01-01):")
        self.label_start.grid(row=0, column=0, padx=10, pady=5, sticky="w")
        
        self.start_date_entry = ctk.CTkEntry(self.date_frame, width=150)
        self.start_date_entry.insert(0, datetime.now().strftime("%Y-%m-01"))
        self.start_date_entry.grid(row=0, column=1, padx=10, pady=5)

        self.label_end = ctk.CTkLabel(self.date_frame, text="تاريخ نهاية التقرير (مثال 2025-01-31):")
        self.label_end.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        
        self.end_date_entry = ctk.CTkEntry(self.date_frame, width=150)
        self.end_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.end_date_entry.grid(row=1, column=1, padx=10, pady=5)

        # --- زر التشغيل ---
        self.process_btn = ctk.CTkButton(self, text="ابدأ عملية سحب البيانات", command=self.start_thread, height=50, font=("Arial", 16, "bold"))
        self.process_btn.pack(pady=20)

        # --- جدول عرض البيانات الصغير (Preview) ---
        self.preview_label = ctk.CTkLabel(self, text="معاينة البيانات المسحوبة (آخر 10 سجلات):", font=("Arial", 12, "italic"))
        self.preview_label.pack(pady=2)

        self.textbox = ctk.CTkTextbox(self, width=650, height=250)
        self.textbox.pack(pady=10, padx=20)
        
        # --- شريط الحالة ---
        self.status_label = ctk.CTkLabel(self, text="الحالة: البرنامج جاهز للاتصال", text_color="blue", font=("Arial", 14))
        self.status_label.pack(pady=10)

    def update_status(self, text, color="black"):
        self.status_label.configure(text=f"الحالة: {text}", text_color=color)

    def start_thread(self):
        # تصفير المربع النصي عند كل محاولة جديدة
        self.textbox.delete("1.0", "end")
        thread = threading.Thread(target=self.run_process)
        thread.start()

    def run_process(self):
        ip = self.ip_entry.get()
        s_date = self.start_date_entry.get()
        e_date = self.end_date_entry.get()
        
        zk = ZK(ip, port=4370, timeout=5)
        conn = None
        
        try:
            self.update_status("جاري محاولة الاتصال بالجهاز...", "orange")
            conn = zk.connect()
            conn.disable_device()
            
            self.update_status("تم الاتصال بنجاح. جاري سحب البصمات...", "blue")
            attendances = conn.get_attendance()
            
            if not attendances:
                messagebox.showwarning("تنبيه", "الجهاز لا يحتوي على أي سجلات.")
                return

            # تحويل البيانات إلى DataFrame
            data = []
            for att in attendances:
                data.append({
                    'User_ID': att.user_id,
                    'Timestamp': att.timestamp,
                    'Status': att.status
                })
            
            df = pd.DataFrame(data)
            df['Date'] = df['Timestamp'].dt.strftime('%Y-%m-%d')
            df['Time'] = df['Timestamp'].dt.strftime('%H:%M:%S')

            # الفلترة حسب التاريخ المختيار
            mask = (df['Date'] >= s_date) & (df['Date'] <= e_date)
            df_filtered = df.loc[mask].copy()

            if df_filtered.empty:
                self.update_status("لا توجد بيانات في هذه الفترة", "red")
                messagebox.showinfo("معلومة", "لا توجد حركات بصمة في الفترة المحددة.")
                return

            # عرض عينة من البيانات في الواجهة ليراها المستخدم
            self.textbox.insert("0.0", "رقم الموظف \t التاريخ \t الوقت \t الحالة\n")
            self.textbox.insert("2.0", "-"*60 + "\n")
            preview_data = df_filtered.tail(10) # عرض آخر 10 بصمات
            for _, row in preview_data.iterrows():
                self.textbox.insert("end", f"{row['User_ID']} \t {row['Date']} \t {row['Time']} \t {row['Status']}\n")

            # عملية الـ Pivot (حساب الحضور والانصراف)
            pivot_df = df_filtered.pivot_table(
                index=['User_ID', 'Date'], 
                values='Time', 
                aggfunc=['min', 'max']
            ).reset_index()
            pivot_df.columns = ['الموظف', 'التاريخ', 'أول بصمة', 'آخر بصمة']

            self.update_status("تم جلب البيانات! اختر مكان الحفظ.", "green")

            # طلب مكان حفظ الملف من المستخدم
            save_path = filedialog.asksaveasfilename(
                title="حفظ تقرير الحضور",
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialfile=f"Attendance_{s_date}_to_{e_date}"
            )
            
            if save_path:
                pivot_df.to_excel(save_path, index=False)
                messagebox.showinfo("نجاح", f"تم استخراج التقرير وحفظه بنجاح في:\n{save_path}")
                self.update_status("اكتملت العملية بنجاح", "green")
            else:
                self.update_status("تم إلغاء الحفظ", "gray")

        except Exception as e:
            self.update_status(f"خطأ: {str(e)}", "red")
            messagebox.showerror("خطأ في الاتصال", f"تأكد من الآي بي أو توصيلات الشبكة:\n{e}")
        
        finally:
            if conn:
                conn.enable_device()
                conn.disconnect()

if __name__ == "__main__":
    app = AttendanceApp()
    app.mainloop()