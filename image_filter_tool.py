import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk


class ImageFilterTool:
    def __init__(self, root):
        self.root = root
        self.root.title("图像处理工具 - 图像降噪")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        self.original_image = None
        self.filtered_image = None
        self.display_original = None
        self.display_filtered = None
        
        self.create_ui()
        
    def create_ui(self):
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(fill=tk.X)
        
        ttk.Button(control_frame, text="打开图像", command=self.load_image).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(control_frame, text="选择滤波算法:").pack(side=tk.LEFT, padx=(20, 5))
        
        self.filter_var = tk.StringVar(value="均值滤波")
        filter_options = ["均值滤波", "高斯滤波", "双边滤波"]
        self.filter_combo = ttk.Combobox(
            control_frame, 
            textvariable=self.filter_var, 
            values=filter_options, 
            state="readonly",
            width=15
        )
        self.filter_combo.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="滤波", command=self.apply_filter).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="保存", command=self.save_image).pack(side=tk.LEFT, padx=5)
        
        param_frame = ttk.LabelFrame(self.root, text="滤波参数", padding="10")
        param_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(param_frame, text="卷积核大小 (奇数):").grid(row=0, column=0, padx=5, pady=5)
        self.kernel_var = tk.IntVar(value=5)
        self.kernel_spin = ttk.Spinbox(param_frame, from_=1, to=31, increment=2, textvariable=self.kernel_var, width=10)
        self.kernel_spin.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(param_frame, text="SigmaX (高斯/双边):").grid(row=0, column=2, padx=5, pady=5)
        self.sigma_var = tk.DoubleVar(value=50)
        self.sigma_spin = ttk.Spinbox(param_frame, from_=0, to=200, increment=5, textvariable=self.sigma_var, width=10)
        self.sigma_spin.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(param_frame, text="SigmaColor (双边):").grid(row=1, column=0, padx=5, pady=5)
        self.sigma_color_var = tk.DoubleVar(value=50)
        self.sigma_color_spin = ttk.Spinbox(param_frame, from_=0, to=200, increment=5, textvariable=self.sigma_color_var, width=10)
        self.sigma_color_spin.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(param_frame, text="SigmaSpace (双边):").grid(row=1, column=2, padx=5, pady=5)
        self.sigma_space_var = tk.DoubleVar(value=50)
        self.sigma_space_spin = ttk.Spinbox(param_frame, from_=0, to=200, increment=5, textvariable=self.sigma_space_var, width=10)
        self.sigma_space_spin.grid(row=1, column=3, padx=5, pady=5)
        
        image_frame = ttk.Frame(self.root, padding="10")
        image_frame.pack(fill=tk.BOTH, expand=True)
        
        original_frame = ttk.LabelFrame(image_frame, text="原始图像", padding="5")
        original_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.original_canvas = tk.Canvas(original_frame, bg="gray", highlightthickness=1, highlightbackground="gray")
        self.original_canvas.pack(fill=tk.BOTH, expand=True)
        
        self.original_label = ttk.Label(self.original_canvas, text="请点击'打开图像'按钮加载图像", background="gray")
        self.original_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        filtered_frame = ttk.LabelFrame(image_frame, text="滤波后图像", padding="5")
        filtered_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.filtered_canvas = tk.Canvas(filtered_frame, bg="gray", highlightthickness=1, highlightbackground="gray")
        self.filtered_canvas.pack(fill=tk.BOTH, expand=True)
        
        self.filtered_label = ttk.Label(self.filtered_canvas, text="请选择滤波算法并点击'滤波'按钮", background="gray")
        self.filtered_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        status_frame = ttk.Frame(self.root, padding="5")
        status_frame.pack(fill=tk.X)
        
        self.status_var = tk.StringVar(value="就绪: 请打开图像")
        ttk.Label(status_frame, textvariable=self.status_var, relief=tk.SUNKEN).pack(fill=tk.X)
        
        self.original_canvas.bind("<Configure>", lambda e: self.display_image(self.original_image, self.original_canvas, "original"))
        self.filtered_canvas.bind("<Configure>", lambda e: self.display_image(self.filtered_image, self.filtered_canvas, "filtered"))
        
    def load_image(self):
        file_path = filedialog.askopenfilename(
            title="选择图像文件",
            filetypes=[
                ("图像文件", "*.jpg *.jpeg *.png *.bmp *.tiff *.tif"),
                ("JPEG文件", "*.jpg *.jpeg"),
                ("PNG文件", "*.png"),
                ("BMP文件", "*.bmp"),
                ("TIFF文件", "*.tiff *.tif"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.original_image = cv2.imdecode(np.fromfile(file_path, dtype=np.uint8), cv2.IMREAD_COLOR)
                if self.original_image is None:
                    raise ValueError("无法读取图像文件")
                
                self.filtered_image = None
                self.display_image(self.original_image, self.original_canvas, "original")
                self.display_image(None, self.filtered_canvas, "filtered")
                self.filtered_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
                
                h, w = self.original_image.shape[:2]
                self.status_var.set(f"已加载图像: {w}x{h} 像素")
            except Exception as e:
                messagebox.showerror("错误", f"加载图像失败: {str(e)}")
    
    def display_image(self, cv_image, canvas, canvas_type):
        if cv_image is None:
            return
        
        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            return
        
        h, w = cv_image.shape[:2]
        scale = min(canvas_width / w, canvas_height / h)
        new_w = int(w * scale)
        new_h = int(h * scale)
        
        resized = cv2.resize(cv_image, (new_w, new_h), interpolation=cv2.INTER_AREA)
        
        if len(resized.shape) == 3:
            rgb_image = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        else:
            rgb_image = cv2.cvtColor(resized, cv2.COLOR_GRAY2RGB)
        
        pil_image = Image.fromarray(rgb_image)
        tk_image = ImageTk.PhotoImage(pil_image)
        
        canvas.delete("all")
        x = (canvas_width - new_w) // 2
        y = (canvas_height - new_h) // 2
        canvas.create_image(x, y, anchor=tk.NW, image=tk_image)
        
        if canvas_type == "original":
            self.display_original = tk_image
        else:
            self.display_filtered = tk_image
            
            self.filtered_label.place_forget()
    
    def apply_filter(self):
        if self.original_image is None:
            messagebox.showwarning("警告", "请先打开图像")
            return
        
        try:
            kernel_size = self.kernel_var.get()
            if kernel_size % 2 == 0:
                kernel_size += 1
                self.kernel_var.set(kernel_size)
            
            filter_type = self.filter_var.get()
            
            if filter_type == "均值滤波":
                self.filtered_image = self.mean_filter(self.original_image, kernel_size)
            elif filter_type == "高斯滤波":
                sigma = self.sigma_var.get()
                self.filtered_image = self.gaussian_filter(self.original_image, kernel_size, sigma)
            elif filter_type == "双边滤波":
                sigma_color = self.sigma_color_var.get()
                sigma_space = self.sigma_space_var.get()
                self.filtered_image = self.bilateral_filter(self.original_image, kernel_size, sigma_color, sigma_space)
            
            self.display_image(self.filtered_image, self.filtered_canvas, "filtered")
            self.status_var.set(f"已应用 {filter_type}")
        except Exception as e:
            messagebox.showerror("错误", f"滤波失败: {str(e)}")
    
    def mean_filter(self, image, kernel_size):
        return cv2.blur(image, (kernel_size, kernel_size))
    
    def gaussian_filter(self, image, kernel_size, sigma):
        return cv2.GaussianBlur(image, (kernel_size, kernel_size), sigma)
    
    def bilateral_filter(self, image, d, sigma_color, sigma_space):
        return cv2.bilateralFilter(image, d, sigma_color, sigma_space)
    
    def save_image(self):
        if self.filtered_image is None:
            messagebox.showwarning("警告", "请先对图像进行滤波处理")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存图像",
            defaultextension=".png",
            initialfile="filtered_image.png",
            filetypes=[
                ("PNG文件", "*.png"),
                ("JPEG文件", "*.jpg *.jpeg"),
                ("BMP文件", "*.bmp"),
                ("TIFF文件", "*.tiff *.tif"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                ext = file_path.split('.')[-1].lower()
                
                if ext in ['jpg', 'jpeg']:
                    cv2.imencode('.jpg', self.filtered_image)[1].tofile(file_path)
                elif ext == 'png':
                    cv2.imencode('.png', self.filtered_image)[1].tofile(file_path)
                elif ext == 'bmp':
                    cv2.imencode('.bmp', self.filtered_image)[1].tofile(file_path)
                elif ext in ['tiff', 'tif']:
                    cv2.imencode('.tiff', self.filtered_image)[1].tofile(file_path)
                else:
                    cv2.imencode('.png', self.filtered_image)[1].tofile(file_path)
                
                self.status_var.set(f"图像已保存到: {file_path}")
                messagebox.showinfo("成功", "图像保存成功!")
            except Exception as e:
                messagebox.showerror("错误", f"保存图像失败: {str(e)}")


def main():
    root = tk.Tk()
    app = ImageFilterTool(root)
    root.mainloop()


if __name__ == "__main__":
    main()
