import customtkinter as ctk
import cv2
import os
import pandas as pd
import numpy as np
import face_recognition
from PIL import Image, ImageTk
from datetime import datetime
from tkinter import messagebox, ttk
import winsound

# --- MNC BRANDING COLORS ---
COLOR_BLUE = "#1f6aa5"
COLOR_HOVER_BLUE = "#144a73"
COLOR_GREEN = "#2d8a4e"
COLOR_RED = "#f72e2e"
COLOR_HOVER_RED = "#7a2222"
COLOR_ORANGE = "#d48228"
COLOR_BG_DARK = "#0f1113"
COLOR_ACCENT = "#00d4ff"

UI_CYAN = (255, 255, 0)    
UI_AMBER = (0, 191, 255)   
UI_VERIFIED = (0, 255, 0)  

ctk.set_appearance_mode("dark")

class NexusAI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("NEXUS AI | Biometric Terminal")
        self.geometry("1150x750")
        
        self.current_user_role = None
        self.user_display_name = ""
        self.logs_file = "Attendance_History.csv"
        self.excel_export = "Attendance_Report.xlsx" # Tracked for deletion
        self.resources_path = "resources"
        
        if not os.path.exists(self.resources_path): 
            os.makedirs(self.resources_path)
        
        self.show_login_page()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login_page(self):
        self.clear_window()
        self.configure(fg_color="#121212")
        login_frame = ctk.CTkFrame(self, width=380, height=480, corner_radius=20, border_width=1, border_color="#333")
        login_frame.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(login_frame, text="NEXUS AI", font=("Segoe UI", 40, "bold"), text_color=COLOR_BLUE).pack(pady=(40, 10))
        ctk.CTkLabel(login_frame, text="Secure Terminal Access", font=("Segoe UI", 12), text_color="gray").pack(pady=(0, 30))
        
        self.ent_user = ctk.CTkEntry(login_frame, placeholder_text="Username", width=220, height=45, corner_radius=10,font=("Segoe UI",14,"bold"))
        self.ent_user.pack(pady=10)
        self.ent_pass = ctk.CTkEntry(login_frame, placeholder_text="Password", show="*", width=220, height=45, corner_radius=10,font=("Segoe UI",14,"bold"))
        self.ent_pass.pack(pady=10)
        
        self.login_btn = ctk.CTkButton(login_frame, text="LOGIN", command=self.handle_login, width=200, height=45, corner_radius=10, font=("Segoe UI", 14, "bold"), fg_color=COLOR_BLUE, hover_color=COLOR_HOVER_BLUE)
        self.login_btn.pack(pady=40)

    def handle_login(self):
        u, p = self.ent_user.get().strip(), self.ent_pass.get().strip()
        if u == "admin" and p == "1234":
            self.current_user_role = "admin"; self.user_display_name = "ADMIN"; self.show_dashboard()
        elif u == "emp" and p == "0000":
            self.current_user_role = "employee"; self.user_display_name = "STAFF"; self.show_dashboard()
        else:
            messagebox.showerror("Error", "Invalid Credentials")

    def show_dashboard(self):
        self.clear_window()
        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        ctk.CTkLabel(self.sidebar, text="NEXUS AI", font=("Segoe UI", 22, "bold"), text_color=COLOR_ACCENT).pack(pady=20)
        
        ctk.CTkButton(self.sidebar, text="Start Attendance", command=self.run_attendance_window, height=40).pack(pady=10, padx=20, fill="x")
        ctk.CTkButton(self.sidebar, text="Register Face", command=self.open_registration_ui, height=40).pack(pady=10, padx=20, fill="x")
        
        if self.current_user_role == "admin":
            ctk.CTkButton(self.sidebar, text="Attendance History", command=self.show_internal_history, height=40).pack(pady=10, padx=20, fill="x")
            ctk.CTkButton(self.sidebar, text="Export to Excel", command=self.export_to_excel, height=40, fg_color=COLOR_GREEN).pack(pady=10, padx=20, fill="x")
            ctk.CTkButton(self.sidebar, text="Reset Attendance", command=self.reset_attendance, height=40, fg_color=COLOR_ORANGE).pack(pady=10, padx=20, fill="x")
            
        ctk.CTkButton(self.sidebar, text="Logout", command=self.show_login_page, fg_color=COLOR_BLUE, hover_color=COLOR_HOVER_BLUE).pack(side="bottom", pady=10, padx=20, fill="x")
        ctk.CTkButton(self.sidebar, text="Exit App", command=self.quit, fg_color=COLOR_RED, hover_color=COLOR_HOVER_RED).pack(side="bottom", pady=10, padx=20, fill="x")
        
        self.main_view = ctk.CTkFrame(self, fg_color=COLOR_BG_DARK)
        self.main_view.pack(side="right", expand=True, fill="both", padx=20, pady=20)
        ctk.CTkLabel(self.main_view, text="SYSTEM READY", font=("Segoe UI", 32, "bold"), text_color=COLOR_ACCENT).place(relx=0.5, rely=0.45, anchor="center")
        ctk.CTkLabel(self.main_view, text=f"Welcome, {self.user_display_name}", font=("Segoe UI", 18), text_color="gray").place(relx=0.5, rely=0.53, anchor="center")

    def draw_ui(self, frame, loc, text, color):
        t, r, b, l = loc
        ln, th = 40, 2 
        cv2.line(frame, (l, t), (l + ln, t), color, th); cv2.line(frame, (l, t), (l, t + ln), color, th)
        cv2.line(frame, (r, t), (r - ln, t), color, th); cv2.line(frame, (r, t), (r, t + ln), color, th)
        cv2.line(frame, (l, b), (l + ln, b), color, th); cv2.line(frame, (l, b), (l, b - ln), color, th)
        cv2.line(frame, (r, b), (r - ln, b), color, th); cv2.line(frame, (r, b), (r, b - ln), color, th)
        cv2.putText(frame, text, (l, t-15), cv2.FONT_HERSHEY_DUPLEX, 0.7, color, 1)

    def open_registration_ui(self):
        reg_win = ctk.CTkToplevel(self)
        reg_win.geometry("400x450")
        reg_win.title("Biometric Enrollment")
        reg_win.grab_set() 
        
        ctk.CTkLabel(reg_win, text="USER ENROLLMENT", font=("Segoe UI", 18, "bold"), text_color=COLOR_ACCENT).pack(pady=20)
        n_ent = ctk.CTkEntry(reg_win, placeholder_text="Enter Full Name", width=280, height=45)
        n_ent.pack(pady=10)
        i_ent = ctk.CTkEntry(reg_win, placeholder_text="Enter ID", width=280, height=45)
        i_ent.pack(pady=10)
        
        def start_scanner():
            name, sid = n_ent.get().strip().upper(), i_ent.get().strip().upper()
            if not name or not sid:
                messagebox.showwarning("Incomplete", "Please fill all fields.")
                return
            
            cap = cv2.VideoCapture(0)
            stab = 0
            while True:
                ret, frame = cap.read()
                if not ret: break
                disp = frame.copy()
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                faces = face_recognition.face_locations(rgb)
                
                for loc in faces:
                    stab += 1
                    t, r, b, l = loc
                    self.draw_ui(disp, (t, r, b, l), f"HOLD STILL... {int(stab*5)}%", UI_AMBER)
                    if stab >= 20:
                        cv2.imwrite(f"{self.resources_path}/{name}_{sid}.jpg", frame)
                        winsound.Beep(1500, 500)
                        cap.release()
                        cv2.destroyAllWindows()
                        messagebox.showinfo("Success", f"Identity for {name} Secured.")
                        reg_win.destroy()
                        return
                
                cv2.imshow("ENROLLMENT SCANNER", disp)
                if cv2.waitKey(1) & 0xFF == 27: break
            cap.release(); cv2.destroyAllWindows()

        ctk.CTkButton(reg_win, text="Start Scanner", command=start_scanner, width=220, height=45, fg_color=COLOR_BLUE).pack(pady=30)

    def run_attendance_window(self):
        known_enc, known_names = self.load_known_faces_safe()
        if not known_enc: messagebox.showerror("Database Error", "No records found."); return
        cap = cv2.VideoCapture(0)
        stab, last_n = 0, ""
        while True:
            ret, frame = cap.read()
            if not ret: break
            small = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            locs = face_recognition.face_locations(rgb)
            encs = face_recognition.face_encodings(rgb, locs)
            for loc, enc in zip(locs, encs):
                matches = face_recognition.compare_faces(known_enc, enc, tolerance=0.4)
                name = "SCANNING..."
                t, r, b, l = [v * 2 for v in loc]
                if True in matches:
                    name = known_names[matches.index(True)]
                    if name == last_n: stab += 1
                    else: stab = 0
                    last_n = name
                    if stab > 15:
                        winsound.Beep(1000, 300); self.save_log(name)
                        self.draw_ui(frame, (t, r, b, l), "VERIFIED", UI_VERIFIED)
                        cv2.imshow("NEXUS BIOMETRIC", frame); cv2.waitKey(1000)
                        cap.release(); cv2.destroyAllWindows(); return
                self.draw_ui(frame, (t, r, b, l), name, UI_CYAN)
            cv2.imshow("NEXUS BIOMETRIC", frame)
            if cv2.waitKey(1) & 0xFF == 27: break
        cap.release(); cv2.destroyAllWindows()

    def show_internal_history(self):
        for widget in self.main_view.winfo_children(): widget.destroy()
        ctk.CTkLabel(self.main_view, text="ATTENDANCE HISTORY", font=("Segoe UI", 24, "bold"), text_color=COLOR_BLUE).pack(pady=20)
        container = ctk.CTkFrame(self.main_view, fg_color="#1e1e1e", corner_radius=15)
        container.pack(expand=True, fill="both", padx=30, pady=10)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b", rowheight=35, font=("Arial", 11))
        style.configure("Treeview.Heading", background="#1f1f1f", foreground="white", font=("Arial", 12, "bold"))
        cols = ("Name", "Date", "Time")
        tree = ttk.Treeview(container, columns=cols, show="headings")
        for col in cols: tree.heading(col, text=col.upper()); tree.column(col, width=200, anchor="center")
        sc = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        tree.configure(yscroll=sc.set)
        if os.path.exists(self.logs_file):
            df = pd.read_csv(self.logs_file)
            for _, row in df[::-1].iterrows(): tree.insert("", "end", values=list(row))
        tree.pack(side="left", expand=True, fill="both", padx=(10, 0), pady=10); sc.pack(side="right", fill="y", pady=10, padx=(0, 10))
        ctk.CTkButton(self.main_view, text="BACK TO DASHBOARD", command=self.show_dashboard, width=200, height=40, fg_color="#444").pack(pady=20)

    def load_known_faces_safe(self):
        encs, names = [], []
        if not os.path.exists(self.resources_path): return encs, names
        for file in os.listdir(self.resources_path):
            if file.lower().endswith(('.jpg', '.png', '.jpeg')):
                try:
                    img = face_recognition.load_image_file(os.path.join(self.resources_path, file))
                    enc = face_recognition.face_encodings(img)
                    if enc: encs.append(enc[0]); names.append(file.split("_")[0].upper())
                except: continue
        return encs, names

    def save_log(self, name):
        today = datetime.now().strftime("%Y-%m-%d")
        if not os.path.exists(self.logs_file):
            pd.DataFrame(columns=["Name", "Date", "Time"]).to_csv(self.logs_file, index=False)
        df = pd.read_csv(self.logs_file)
        new = pd.DataFrame({"Name": [name], "Date": [today], "Time": [datetime.now().strftime("%H:%M:%S")]})
        pd.concat([df, new], ignore_index=True).to_csv(self.logs_file, index=False)

    def export_to_excel(self):
        if os.path.exists(self.logs_file):
            pd.read_csv(self.logs_file).to_excel(self.excel_export, index=False)
            messagebox.showinfo("Exported", f"Report saved as {self.excel_export}")

    # --- UPDATED RESET ATTENDANCE (CLEANS EXCEL TOO) ---
    def reset_attendance(self):
        if messagebox.askyesno("Confirm Delete", "Warning: This will delete ALL Excel reports. Proceed?"):
            # Delete CSV (Internal Logs)
            if os.path.exists(self.logs_file):
                os.remove(self.logs_file)
            
            # Delete XLSX (Exported Reports)
            if os.path.exists(self.excel_export):
                try:
                    os.remove(self.excel_export)
                except PermissionError:
                    messagebox.showwarning("File Open", "Close 'Attendance_Report.xlsx' before resetting to delete it.")

            # Re-initialize empty CSV
            pd.DataFrame(columns=["Name", "Date", "Time"]).to_csv(self.logs_file, index=False)
            messagebox.showinfo("System Reset", "All attendance records and generated reports have been deleted.")
            self.show_dashboard()

if __name__ == "__main__":
    app = NexusAI(); app.mainloop()