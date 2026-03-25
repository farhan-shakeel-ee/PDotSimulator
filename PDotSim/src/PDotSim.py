# -*- coding: utf-8 -*-
"""
Created on Wed Mar 25 22:07:38 2026

@author: Farhan Shakeel
"""

# -*- coding: utf-8 -*-
"""
Advanced Multi-Function Graph Simulator Pro
Created by: Farhan Shakeel
Version: 7.3 - Added complex number support with j notation
Features: Add/remove functions, color selection, operations (add, multiply, convolution, etc.)
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d import Axes3D
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class FunctionWave:
    """Class to store each function/wave"""
    def __init__(self, equation="sin(x)", color="blue", active=True, plot_type="real"):
        self.equation = equation
        self.color = color
        self.active = active
        self.id = None
        self.plot_type = plot_type  # 'real', 'imag', 'magnitude', 'phase'

class AdvancedGraphSimulator:
    """
    Professional Multi-Function Graphing Calculator with Complex Number Support
    """
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("P Dot Multi-Function Graph Simulator")
        self.root.geometry("1800x1000")
        
        # Variables
        self.graph_type = tk.StringVar(value="2D")
        self.x_min = tk.DoubleVar(value=-10)
        self.x_max = tk.DoubleVar(value=10)
        self.y_min = tk.DoubleVar(value=-10)
        self.y_max = tk.DoubleVar(value=10)
        self.resolution = tk.IntVar(value=500)
        
        # List of functions
        self.functions = []
        self.next_id = 0
        
        # Operation result function
        self.result_function = None
        self.operation_type = tk.StringVar(value="None")
        
        # 3D settings
        self.color_map = tk.StringVar(value="viridis")
        self.show_colorbar = tk.BooleanVar(value=True)
        
        # Zoom state
        self.zoom_stack = []
        
        # Safe math functions with complex number support
        self.safe_dict = {
            'sin': np.sin, 'cos': np.cos, 'tan': np.tan,
            'arcsin': np.arcsin, 'arccos': np.arccos, 'arctan': np.arctan,
            'sinh': np.sinh, 'cosh': np.cosh, 'tanh': np.tanh,
            'exp': np.exp, 'log': np.log, 'log10': np.log10,
            'sqrt': np.sqrt, 'abs': np.abs, 'floor': np.floor, 'ceil': np.ceil,
            'pi': np.pi, 'e': np.e, 'tau': 2*np.pi,
            'real': np.real, 'imag': np.imag, 'conj': np.conj,
            'angle': np.angle, 'phase': np.angle,
        }
        
        # Add custom functions with complex support
        self.safe_dict['sinc'] = lambda x: np.sinc(x/np.pi) if not isinstance(x, complex) else np.sinc(x/np.pi)
        self.safe_dict['heaviside'] = lambda x: 1 if x >= 0 else 0
        self.safe_dict['rect'] = lambda x: 1 if abs(x) <= 0.5 else 0
        self.safe_dict['tri'] = lambda x: max(0, 1 - abs(x))
        self.safe_dict['square'] = lambda x: 1 if np.sin(x) >= 0 else -1
        
        # Complex exponential and related functions
        self.safe_dict['j'] = 1j
        self.safe_dict['i'] = 1j  # Also support i as complex unit
        self.safe_dict['expj'] = lambda x: np.exp(1j * x)
        self.safe_dict['cis'] = lambda x: np.cos(x) + 1j * np.sin(x)
        
        self.setup_ui()
        self.setup_menu()
        self.setup_keyboard_shortcuts()
        
        # Add initial function
        self.add_function()
        
    def setup_ui(self):
        """Setup the user interface"""
        
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel - Controls (scrollable)
        control_frame = ttk.LabelFrame(main_frame, text="Controls", padding=10)
        control_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 5))
        
        # Create canvas for scrolling with fixed width
        canvas = tk.Canvas(control_frame, height=800, width=480, highlightthickness=0)
        scrollbar = ttk.Scrollbar(control_frame, orient="vertical", command=canvas.yview)
        
        # Create scrollable frame inside canvas
        scrollable_frame = ttk.Frame(canvas)
        
        # Configure scrolling
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        scrollable_frame.bind("<Configure>", on_frame_configure)
        
        # Create window in canvas
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_reqwidth())
        
        # Update canvas window width when canvas resizes
        def on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas.bind("<Configure>", on_canvas_configure)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # ========== MOUSE WHEEL SCROLLING FOR SIDEBAR ==========
        def on_mousewheel(event):
            """Scroll the canvas when mouse wheel is used"""
            if event.delta:
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            elif event.num == 4:
                canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                canvas.yview_scroll(1, "units")
            elif hasattr(event, 'delta') and event.delta:
                canvas.yview_scroll(int(-1 * event.delta), "units")
        
        canvas.bind_all("<MouseWheel>", on_mousewheel)
        canvas.bind_all("<Button-4>", on_mousewheel)
        canvas.bind_all("<Button-5>", on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", on_mousewheel)
        scrollable_frame.bind("<Button-4>", on_mousewheel)
        scrollable_frame.bind("<Button-5>", on_mousewheel)
        # ========== END MOUSE WHEEL SCROLLING ==========
        
        # View mode
        view_frame = ttk.LabelFrame(scrollable_frame, text="View Mode", padding=10)
        view_frame.pack(fill=tk.X, pady=5, padx=5)
        
        ttk.Button(view_frame, text="📊 2D View", command=self.switch_to_2d, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(view_frame, text="🌐 3D View", command=self.switch_to_3d, width=15).pack(side=tk.LEFT, padx=5)
        
        # Functions section
        func_frame = ttk.LabelFrame(scrollable_frame, text="Functions", padding=10)
        func_frame.pack(fill=tk.X, pady=5, padx=5)
        
        self.functions_container = ttk.Frame(func_frame)
        self.functions_container.pack(fill=tk.X)
        
        # Add function button
        ttk.Button(func_frame, text="➕ Add Function", command=self.add_function).pack(pady=5)
        
        # Operations section
        op_frame = ttk.LabelFrame(scrollable_frame, text="Mathematical Operations", padding=10)
        op_frame.pack(fill=tk.X, pady=5, padx=5)
        
        operations = [
            ("None", "None"),
            ("➕ Addition", "add"),
            ("➖ Subtraction", "subtract"),
            ("✖️ Multiplication", "multiply"),
            ("📈 Convolution", "convolution"),
            ("📉 Differentiation", "differentiate"),
            ("∫ Integration", "integrate"),
            ("🎯 Sampling", "sample"),
            ("🔄 Modulation", "modulate"),
            ("🚪 Gating", "gate"),
            ("⚡ Even Part", "even"),
            ("⚡ Odd Part", "odd"),
            ("📊 Superposition", "superposition"),
            ("🌊 Interference", "interference"),
        ]
        
        for name, value in operations:
            ttk.Radiobutton(op_frame, text=name, variable=self.operation_type, 
                           value=value, command=self.update_graph).pack(anchor=tk.W, pady=2)
        
        # Range controls
        range_frame = ttk.LabelFrame(scrollable_frame, text="Axis Ranges", padding=10)
        range_frame.pack(fill=tk.X, pady=5, padx=5)
        
        ttk.Label(range_frame, text="X Min:").grid(row=0, column=0, sticky=tk.W, pady=2, padx=2)
        self.x_min_entry = ttk.Entry(range_frame, textvariable=self.x_min, width=8)
        self.x_min_entry.grid(row=0, column=1, padx=5, pady=2)
        self.x_min_entry.bind('<Return>', lambda e: self.update_graph())
        
        ttk.Label(range_frame, text="X Max:").grid(row=0, column=2, sticky=tk.W, pady=2, padx=2)
        self.x_max_entry = ttk.Entry(range_frame, textvariable=self.x_max, width=8)
        self.x_max_entry.grid(row=0, column=3, padx=5, pady=2)
        self.x_max_entry.bind('<Return>', lambda e: self.update_graph())
        
        ttk.Label(range_frame, text="Y Min:").grid(row=1, column=0, sticky=tk.W, pady=2, padx=2)
        self.y_min_entry = ttk.Entry(range_frame, textvariable=self.y_min, width=8)
        self.y_min_entry.grid(row=1, column=1, padx=5, pady=2)
        self.y_min_entry.bind('<Return>', lambda e: self.update_graph())
        
        ttk.Label(range_frame, text="Y Max:").grid(row=1, column=2, sticky=tk.W, pady=2, padx=2)
        self.y_max_entry = ttk.Entry(range_frame, textvariable=self.y_max, width=8)
        self.y_max_entry.grid(row=1, column=3, padx=5, pady=2)
        self.y_max_entry.bind('<Return>', lambda e: self.update_graph())
        
        # Resolution
        res_frame = ttk.LabelFrame(scrollable_frame, text="Quality", padding=10)
        res_frame.pack(fill=tk.X, pady=5, padx=5)
        
        self.res_label = ttk.Label(res_frame, text=f"Resolution: {self.resolution.get()}")
        self.res_label.pack(anchor=tk.W)
        
        res_scale = ttk.Scale(res_frame, from_=100, to=1000, variable=self.resolution,
                               command=lambda e: [self.update_graph(), 
                                                  self.res_label.config(text=f"Resolution: {self.resolution.get()}")])
        res_scale.pack(fill=tk.X, pady=5)
        
        # Control buttons
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(fill=tk.X, pady=10, padx=5)
        
        ttk.Button(btn_frame, text="🗑️ Clear All", command=self.clear_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔄 Reset View", command=self.reset_view).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📏 Auto Scale", command=self.auto_scale).pack(side=tk.LEFT, padx=5)
        
        # Zoom info
        zoom_frame = ttk.LabelFrame(scrollable_frame, text="Zoom Controls", padding=10)
        zoom_frame.pack(fill=tk.X, pady=5, padx=5)
        
        ttk.Label(zoom_frame, text="🖱️ Click + Drag to Zoom").pack(anchor=tk.W)
        ttk.Label(zoom_frame, text="⌨️ Ctrl + '+/-' : Zoom In/Out").pack(anchor=tk.W)
        ttk.Label(zoom_frame, text="⌨️ Ctrl + '0' : Reset View").pack(anchor=tk.W)
        ttk.Label(zoom_frame, text="⌨️ Ctrl + 'Z' : Undo Zoom").pack(anchor=tk.W)
        
        # Complex number info
        complex_frame = ttk.LabelFrame(scrollable_frame, text="Complex Numbers", padding=10)
        complex_frame.pack(fill=tk.X, pady=5, padx=5)
        
        ttk.Label(complex_frame, text="💡 Use 'j' for imaginary unit:").pack(anchor=tk.W)
        ttk.Label(complex_frame, text="   exp(j*x) = cos(x) + j*sin(x)").pack(anchor=tk.W)
        ttk.Label(complex_frame, text="   real(), imag(), abs(), angle(), conj()").pack(anchor=tk.W)
        ttk.Label(complex_frame, text="   Developed by Engr. Muhammmad Farhan Shakeel").pack(anchor=tk.W)
        ttk.Label(complex_frame, text="   📩 2024ee76@student.uet.edu.pk").pack(anchor=tk.W)
        
        # Add a spacer at the bottom for better scrolling
        ttk.Frame(scrollable_frame, height=10).pack()
        
        # Right panel - Graph
        graph_frame = ttk.LabelFrame(main_frame, text="Graph Display", padding=5)
        graph_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(12, 9), dpi=100, facecolor='white')
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Add zoom events
        self.canvas.mpl_connect('button_press_event', self.on_mouse_press)
        self.canvas.mpl_connect('button_release_event', self.on_mouse_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_mouse_move)
        
        # Add toolbar
        toolbar = NavigationToolbar2Tk(self.canvas, graph_frame)
        toolbar.update()
        
        # Status bar
        self.status_bar = ttk.Label(self.root, text="✅ Ready | Complex numbers supported with 'j' notation | Use mouse wheel to scroll sidebar", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Zoom variables
        self.zoom_start_x = None
        self.zoom_start_y = None
        
        # Bind mouse wheel to all widgets after UI is built
        def bind_all_mousewheel(widget):
            widget.bind("<MouseWheel>", on_mousewheel)
            widget.bind("<Button-4>", on_mousewheel)
            widget.bind("<Button-5>", on_mousewheel)
            for child in widget.winfo_children():
                bind_all_mousewheel(child)
        
        # Apply mouse wheel binding to all controls
        self.root.after(100, lambda: bind_all_mousewheel(scrollable_frame))
        
        self.update_graph()
        
    def add_function(self):
        """Add a new function to the list"""
        func = FunctionWave(equation="sin(x)", color=self.get_next_color())
        func.id = self.next_id
        self.next_id += 1
        self.functions.append(func)
        self.create_function_widget(func)
        self.update_graph()
        
    def get_next_color(self):
        """Get next color for new function"""
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', 
                  '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf',
                  '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
        idx = len(self.functions) % len(colors)
        return colors[idx]
    
    def create_function_widget(self, func):
        """Create UI widget for a function"""
        frame = ttk.Frame(self.functions_container)
        frame.pack(fill=tk.X, pady=2)
        
        # Active checkbox
        active_var = tk.BooleanVar(value=func.active)
        def toggle_active():
            func.active = active_var.get()
            self.update_graph()
        cb = ttk.Checkbutton(frame, variable=active_var, command=toggle_active)
        cb.pack(side=tk.LEFT)
        
        # Equation entry
        entry = ttk.Entry(frame, width=30, font=('Courier', 9))
        entry.insert(0, func.equation)
        entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        def on_change(event=None):
            func.equation = entry.get()
            self.update_graph()
        entry.bind('<KeyRelease>', on_change)
        
        # Plot type selector for complex functions
        plot_type_var = tk.StringVar(value=func.plot_type)
        plot_combo = ttk.Combobox(frame, textvariable=plot_type_var, width=10, 
                                   values=['real', 'imag', 'magnitude', 'phase'])
        plot_combo.pack(side=tk.LEFT, padx=2)
        def on_plot_type_change(event=None):
            func.plot_type = plot_type_var.get()
            self.update_graph()
        plot_combo.bind('<<ComboboxSelected>>', on_plot_type_change)
        
        # Color button
        color_btn = ttk.Button(frame, text="🎨", width=3, 
                               command=lambda: self.choose_color(func, color_btn))
        color_btn.pack(side=tk.LEFT, padx=2)
        
        # Remove button
        remove_btn = ttk.Button(frame, text="✖", width=3,
                                command=lambda: self.remove_function(func, frame))
        remove_btn.pack(side=tk.LEFT, padx=2)
        
    def choose_color(self, func, button):
        """Choose color for function"""
        color = colorchooser.askcolor(title="Choose Color", initialcolor=func.color)
        if color[1]:
            func.color = color[1]
            button.configure(style="")
            self.update_graph()
    
    def remove_function(self, func, frame):
        """Remove a function"""
        if len(self.functions) > 1:
            self.functions.remove(func)
            frame.destroy()
            self.update_graph()
        else:
            messagebox.showwarning("Warning", "At least one function is required!")
    
    def parse_equation(self, equation_str, x_values):
        """Parse and evaluate equation for array of x values - supports complex numbers"""
        try:
            if not equation_str or equation_str.strip() == "":
                return np.full_like(x_values, np.nan)
            
            expr = equation_str.strip().replace('^', '**')
            
            # Handle complex numbers - ensure j is recognized
            expr = expr.replace('j', '1j')  # Convert j to 1j for Python complex notation
            
            # Use vectorized evaluation with complex support
            def evaluate_scalar(x):
                try:
                    # Create a copy of safe_dict with current x value
                    eval_dict = self.safe_dict.copy()
                    eval_dict['x'] = x
                    # Convert to complex if needed
                    result = eval(expr, {"__builtins__": {}}, eval_dict)
                    
                    # Handle different result types
                    if isinstance(result, complex):
                        return result
                    elif isinstance(result, (int, float)):
                        # Check if we should convert to complex
                        if 'j' in expr or '1j' in expr:
                            return complex(result)
                        return float(result)
                    else:
                        return np.nan
                        
                except Exception as e:
                    # For debugging - can be commented out
                    # print(f"Error evaluating {expr} at x={x}: {e}")
                    return np.nan
            
            # Vectorize the evaluation
            vec_func = np.vectorize(evaluate_scalar, otypes=[np.complex128])
            result = vec_func(x_values)
            
            # Handle the case where the function is real-valued
            if not np.any(np.iscomplex(result)):
                result = np.real(result)
                
            return result
            
        except Exception as e:
            print(f"Equation parsing error: {e}")
            return np.full_like(x_values, np.nan)
    
    def get_plot_data(self, y_values, plot_type):
        """Extract appropriate data based on plot type for complex numbers"""
        if np.issubdtype(y_values.dtype, np.complexfloating):
            if plot_type == 'real':
                return np.real(y_values)
            elif plot_type == 'imag':
                return np.imag(y_values)
            elif plot_type == 'magnitude':
                return np.abs(y_values)
            elif plot_type == 'phase':
                return np.angle(y_values)
            else:
                return np.real(y_values)
        else:
            return y_values
    
    def evaluate_all_functions(self, x_values):
        """Evaluate all active functions"""
        results = {}
        for func in self.functions:
            if func.active:
                y = self.parse_equation(func.equation, x_values)
                results[func] = y
        return results
    
    def perform_operation(self, x_values, functions_data):
        """Perform selected mathematical operation on functions"""
        if not functions_data:
            return None, None
        
        # Get first function for reference
        funcs = list(functions_data.keys())
        y_values = list(functions_data.values())
        
        op = self.operation_type.get()
        
        if op == "None":
            return None, None
        
        elif op == "add" or op == "superposition":
            result = np.sum(y_values, axis=0)
            return result, "Sum of all functions"
        
        elif op == "subtract":
            result = y_values[0]
            for y in y_values[1:]:
                result = result - y
            return result, f"{funcs[0].equation} - (others)"
        
        elif op == "multiply":
            result = np.prod(y_values, axis=0)
            return result, "Product of all functions"
        
        elif op == "convolution" and len(functions_data) >= 2:
            try:
                dx = x_values[1] - x_values[0]
                conv_result = np.convolve(y_values[0], y_values[1], mode='same') * dx
                return conv_result, f"{funcs[0].equation} * {funcs[1].equation} (convolution)"
            except:
                return None, None
        
        elif op == "differentiate":
            dx = x_values[1] - x_values[0]
            result = np.gradient(y_values[0], dx)
            return result, f"d/dx({funcs[0].equation})"
        
        elif op == "integrate":
            dx = x_values[1] - x_values[0]
            result = np.cumsum(y_values[0]) * dx
            return result, f"∫{funcs[0].equation} dx"
        
        elif op == "sample":
            sample_rate = max(1, len(x_values) // 50)
            sampled = np.zeros_like(x_values, dtype=np.complex128)
            sample_indices = np.arange(0, len(x_values), sample_rate)
            sampled[sample_indices] = y_values[0][sample_indices]
            return sampled, f"Sampled {funcs[0].equation}"
        
        elif op == "modulate":
            carrier = np.sin(2 * np.pi * 5 * x_values / (x_values[-1] - x_values[0]))
            result = y_values[0] * carrier
            return result, f"{funcs[0].equation} × carrier"
        
        elif op == "gate":
            gate = np.where(np.abs(x_values) < 5, 1, 0)
            result = y_values[0] * gate
            return result, f"Gated {funcs[0].equation}"
        
        elif op == "even":
            result = (y_values[0] + np.flip(y_values[0])) / 2
            return result, f"Even part of {funcs[0].equation}"
        
        elif op == "odd":
            result = (y_values[0] - np.flip(y_values[0])) / 2
            return result, f"Odd part of {funcs[0].equation}"
        
        elif op == "interference" and len(functions_data) >= 2:
            result = y_values[0] + y_values[1]
            return result, f"Interference: {funcs[0].equation} + {funcs[1].equation}"
        
        return None, None
    
    def draw_2d(self, ax):
        """Draw 2D graphs with multiple functions"""
        x_min = self.x_min.get()
        x_max = self.x_max.get()
        resolution = self.resolution.get()
        
        if x_min >= x_max:
            x_min, x_max = -10, 10
            self.x_min.set(-10)
            self.x_max.set(10)
        
        x = np.linspace(x_min, x_max, resolution)
        
        # Evaluate all active functions
        functions_data = self.evaluate_all_functions(x)
        
        # Plot each function
        all_y = []
        for func, y in functions_data.items():
            if func.active:
                # Get plot data based on plot type
                plot_y = self.get_plot_data(y, func.plot_type)
                valid_mask = ~np.isnan(plot_y) & ~np.isinf(plot_y)
                if np.any(valid_mask):
                    label = f"{func.equation}"
                    if np.issubdtype(y.dtype, np.complexfloating) and func.plot_type != 'real':
                        label += f" ({func.plot_type})"
                    ax.plot(x[valid_mask], plot_y[valid_mask], color=func.color, 
                           linewidth=2, label=label)
                    all_y.extend(plot_y[valid_mask])
        
        # Perform and plot operation if selected
        op_result, op_label = self.perform_operation(x, functions_data)
        if op_result is not None:
            # For operation results, plot magnitude by default
            if np.issubdtype(op_result.dtype, np.complexfloating):
                plot_result = np.abs(op_result)
                op_label += " (magnitude)"
            else:
                plot_result = op_result
            valid_mask = ~np.isnan(plot_result) & ~np.isinf(plot_result)
            if np.any(valid_mask):
                ax.plot(x[valid_mask], plot_result[valid_mask], 'k--', 
                       linewidth=3, label=f"Result: {op_label}", alpha=0.8)
                all_y.extend(plot_result[valid_mask])
        
        # Auto-scale y-axis
        if all_y and (self.y_min.get() >= self.y_max.get()):
            y_min, y_max = min(all_y), max(all_y)
            if y_min != y_max:
                margin = (y_max - y_min) * 0.1
                self.y_min.set(y_min - margin)
                self.y_max.set(y_max + margin)
                self.y_min_entry.delete(0, tk.END)
                self.y_min_entry.insert(0, f"{y_min - margin:.2f}")
                self.y_max_entry.delete(0, tk.END)
                self.y_max_entry.insert(0, f"{y_max + margin:.2f}")
        
        ax.legend(loc='upper right', fontsize=9, framealpha=0.9)
        ax.grid(True, alpha=0.3)
        ax.axhline(y=0, color='k', linewidth=0.5)
        ax.axvline(x=0, color='k', linewidth=0.5)
        ax.set_xlabel('x', fontsize=12)
        ax.set_ylabel('y', fontsize=12)
        
        op_text = f" | Operation: {self.operation_type.get().title()}" if self.operation_type.get() != "None" else ""
        ax.set_title(f'Multi-Function Graph ({len([f for f in self.functions if f.active])} active functions){op_text}', fontsize=14)
        
        return ax
    
    def draw_3d(self, ax):
        """Draw 3D surface for first active function"""
        x_min = self.x_min.get()
        x_max = self.x_max.get()
        y_min = self.y_min.get()
        y_max = self.y_max.get()
        resolution = min(self.resolution.get(), 80)
        
        # Get first active function for 3D
        active_functions = [f for f in self.functions if f.active]
        if not active_functions:
            return ax
        
        func = active_functions[0]
        eq = func.equation
        
        x = np.linspace(x_min, x_max, resolution)
        y = np.linspace(y_min, y_max, resolution)
        X, Y = np.meshgrid(x, y)
        
        # Evaluate 3D function with complex support
        Z = np.zeros_like(X, dtype=np.complex128)
        for i in range(X.shape[0]):
            for j in range(X.shape[1]):
                try:
                    expr = eq.replace('^', '**').replace('j', '1j')
                    eval_dict = self.safe_dict.copy()
                    eval_dict['x'] = X[i, j]
                    eval_dict['y'] = Y[i, j]
                    result = eval(expr, {"__builtins__": {}}, eval_dict)
                    if isinstance(result, complex):
                        Z[i, j] = np.abs(result)  # Use magnitude for 3D
                    else:
                        Z[i, j] = result
                    if np.isinf(Z[i, j]) or np.isnan(Z[i, j]):
                        Z[i, j] = 0
                except:
                    Z[i, j] = 0
        
        surf = ax.plot_surface(X, Y, np.real(Z), cmap=self.color_map.get(), alpha=0.8, linewidth=0)
        if self.show_colorbar.get():
            self.fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10)
        
        ax.grid(True, alpha=0.3)
        ax.set_xlabel('X', fontsize=12)
        ax.set_ylabel('Y', fontsize=12)
        ax.set_zlabel('Z (magnitude)', fontsize=12)
        ax.set_title(f'3D Surface: {eq}', fontsize=14)
        
        return ax
    
    def update_graph(self):
        """Update the graph"""
        try:
            self.fig.clear()
            
            if self.graph_type.get() == "2D":
                ax = self.fig.add_subplot(111)
                self.draw_2d(ax)
            else:
                ax = self.fig.add_subplot(111, projection='3d')
                self.draw_3d(ax)
            
            self.fig.tight_layout()
            self.canvas.draw()
            self.canvas.flush_events()
            
            active_count = len([f for f in self.functions if f.active])
            self.status_bar.config(text=f"✅ Updated: {active_count} active functions | {datetime.now().strftime('%H:%M:%S')}")
            
        except Exception as e:
            self.status_bar.config(text=f"⚠️ Error: {str(e)[:60]}")
    
    def switch_to_2d(self):
        self.graph_type.set("2D")
        self.update_graph()
        
    def switch_to_3d(self):
        self.graph_type.set("3D")
        self.update_graph()
    
    def on_mouse_press(self, event):
        if event.inaxes and event.button == 1 and self.graph_type.get() == "2D":
            self.zoom_start_x = event.xdata
            self.zoom_start_y = event.ydata
            self.save_current_view()
    
    def on_mouse_release(self, event):
        if event.inaxes and self.zoom_start_x is not None and event.button == 1:
            if event.xdata is not None and event.ydata is not None:
                x1, x2 = sorted([self.zoom_start_x, event.xdata])
                y1, y2 = sorted([self.zoom_start_y, event.ydata])
                if abs(x2 - x1) > 1e-6 and abs(y2 - y1) > 1e-6:
                    self.x_min.set(x1)
                    self.x_max.set(x2)
                    self.y_min.set(y1)
                    self.y_max.set(y2)
                    self.update_graph()
        self.zoom_start_x = None
        self.zoom_start_y = None
    
    def on_mouse_move(self, event):
        if event.inaxes:
            x, y = event.xdata, event.ydata
            if x is not None and y is not None:
                self.status_bar.config(text=f"📍 Position: x={x:.4f}, y={y:.4f}")
    
    def save_current_view(self):
        view = (self.x_min.get(), self.x_max.get(), self.y_min.get(), self.y_max.get())
        self.zoom_stack.append(view)
        if len(self.zoom_stack) > 20:
            self.zoom_stack = self.zoom_stack[-20:]
    
    def zoom_in(self):
        if self.graph_type.get() == "2D":
            x_center = (self.x_min.get() + self.x_max.get()) / 2
            y_center = (self.y_min.get() + self.y_max.get()) / 2
            x_range = (self.x_max.get() - self.x_min.get()) * 0.8
            y_range = (self.y_max.get() - self.y_min.get()) * 0.8
            self.save_current_view()
            self.x_min.set(x_center - x_range / 2)
            self.x_max.set(x_center + x_range / 2)
            self.y_min.set(y_center - y_range / 2)
            self.y_max.set(y_center + y_range / 2)
            self.update_graph()
    
    def zoom_out(self):
        if self.graph_type.get() == "2D":
            x_center = (self.x_min.get() + self.x_max.get()) / 2
            y_center = (self.y_min.get() + self.y_max.get()) / 2
            x_range = (self.x_max.get() - self.x_min.get()) * 1.2
            y_range = (self.y_max.get() - self.y_min.get()) * 1.2
            self.save_current_view()
            self.x_min.set(x_center - x_range / 2)
            self.x_max.set(x_center + x_range / 2)
            self.y_min.set(y_center - y_range / 2)
            self.y_max.set(y_center + y_range / 2)
            self.update_graph()
    
    def undo_zoom(self):
        if self.zoom_stack:
            x_min, x_max, y_min, y_max = self.zoom_stack.pop()
            self.x_min.set(x_min)
            self.x_max.set(x_max)
            self.y_min.set(y_min)
            self.y_max.set(y_max)
            self.update_graph()
    
    def setup_keyboard_shortcuts(self):
        self.root.bind('<Control-plus>', lambda e: self.zoom_in())
        self.root.bind('<Control-minus>', lambda e: self.zoom_out())
        self.root.bind('<Control-0>', lambda e: self.reset_view())
        self.root.bind('<Control-z>', lambda e: self.undo_zoom())
        self.root.bind('<Control-Z>', lambda e: self.undo_zoom())
    
    def setup_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="💾 Save Graph...", command=self.save_graph)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        examples_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Examples", menu=examples_menu)
        
        examples = [
            ("📈 Sine Wave", "sin(x)"),
            ("📉 Cosine Wave", "cos(x)"),
            ("🟢 Square Wave", "square(x)"),
            ("🔵 Triangle Wave", "abs((x % (2*pi)) - pi) * 2/pi"),
            ("🟣 Gaussian", "exp(-x**2)"),
            ("🔴 Sinc", "sinc(x)"),
            ("⚡ Step Function", "heaviside(x)"),
            ("🎯 Pulse", "rect(x/5)"),
        ]
        
        for name, eq in examples:
            examples_menu.add_command(label=name, command=lambda e=eq: self.add_example_function(e))
    
    def add_example_function(self, equation):
        func = FunctionWave(equation=equation, color=self.get_next_color())
        func.id = self.next_id
        self.next_id += 1
        self.functions.append(func)
        self.create_function_widget(func)
        self.update_graph()
    
    def save_graph(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPG files", "*.jpg"), ("PDF files", "*.pdf")]
        )
        if filename:
            self.fig.savefig(filename, dpi=300, bbox_inches='tight')
            self.status_bar.config(text=f"💾 Graph saved to {filename}")
    
    def clear_all(self):
        while len(self.functions) > 1:
            frame = self.functions_container.winfo_children()[-1]
            func = self.functions[-1]
            self.remove_function(func, frame)
        # Clear first function
        self.functions[0].equation = "sin(x)"
        self.functions[0].color = "#1f77b4"
        self.functions[0].active = True
        self.update_graph()
    
    def reset_view(self):
        self.x_min.set(-10)
        self.x_max.set(10)
        self.y_min.set(-10)
        self.y_max.set(10)
        self.update_graph()
    
    def auto_scale(self):
        self.update_graph()
    
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    print("="*70)
    print("   P Dot MULTI-FUNCTION GRAPH SIMULATOR")
    print("   Developed by Engr. Muhammad Farhan Shakeel")
    print("="*70)
    print("\n✨ NEW FEATURES:")
    print("  ✓ Complex numbers support with 'j' notation (e.g., exp(j*x))")
    print("  ✓ Plot types: Real, Imaginary, Magnitude, Phase")
    print("  ✓ Built-in complex functions: real(), imag(), abs(), angle(), conj()")
    print("\n💡 COMPLEX FUNCTION EXAMPLES:")
    print("  • exp(j*x) - Complex exponential")
    print("  • sin(j*x) - Complex sine")
    print("  • 1/(1 + j*x) - Complex rational")
    print("  • sqrt(j*x) - Complex square root")
    print("\n📝 TRY THESE:")
    print("  1. Add a function: exp(j*x)")
    print("  2. Change plot type to 'real' or 'imag' to see components")
    print("  3. Select 'magnitude' to see |exp(j*x)| = 1")
    print("  4. Select 'phase' to see the phase angle")
    print("\n" + "="*70)
    print("\nStarting Graph Simulator with Complex Number Support...\n")
    
    app = AdvancedGraphSimulator()
    app.run()