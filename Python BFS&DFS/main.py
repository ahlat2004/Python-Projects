import tkinter as tk
from tkinter import messagebox, ttk
from collections import deque
import math

class GraphVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Graph Traversal Visualizer")
        self.root.geometry("1200x700")
        
        # Graph data structure
        self.nodes = {}  # {node_id: (x, y)}
        self.edges = []  # [(node1, node2)]
        self.node_counter = 0
        
        # UI state
        self.selected_node = None
        self.first_node_for_edge = None
        self.mode = None
        
        # Traversal state
        self.traversal_active = False
        self.animation_speed = 500  # milliseconds
        
        # Create UI
        self.create_widgets()
        
    def create_widgets(self):
        # Main container
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Left panel for canvas
        left_panel = tk.Frame(main_container)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Control frame
        control_frame = tk.Frame(left_panel, bg='#2c3e50', height=60)
        control_frame.pack(side=tk.TOP, fill=tk.X)
        control_frame.pack_propagate(False)
        
        # Styled buttons
        btn_style = {'bg': '#3498db', 'fg': 'white', 'font': ('Arial', 10, 'bold'), 
                     'relief': tk.FLAT, 'padx': 10, 'pady': 5, 'cursor': 'hand2'}
        
        tk.Button(control_frame, text="➕ Add Node", command=self.add_node_mode, **btn_style).pack(side=tk.LEFT, padx=5, pady=10)
        tk.Button(control_frame, text="🔗 Add Edge", command=self.add_edge_mode, **btn_style).pack(side=tk.LEFT, padx=5, pady=10)
        tk.Button(control_frame, text="🗑️ Clear", command=self.clear_graph, bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'), relief=tk.FLAT, padx=10, pady=5).pack(side=tk.LEFT, padx=5, pady=10)
        
        tk.Frame(control_frame, width=2, bg='#34495e').pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        tk.Button(control_frame, text="🔍 DFS", command=self.perform_dfs, bg='#9b59b6', fg='white', font=('Arial', 10, 'bold'), relief=tk.FLAT, padx=15, pady=5).pack(side=tk.LEFT, padx=5, pady=10)
        tk.Button(control_frame, text="🌊 BFS", command=self.perform_bfs, bg='#1abc9c', fg='white', font=('Arial', 10, 'bold'), relief=tk.FLAT, padx=15, pady=5).pack(side=tk.LEFT, padx=5, pady=10)
        tk.Button(control_frame, text="↺ Reset", command=self.clear_traversal, bg='#f39c12', fg='white', font=('Arial', 10, 'bold'), relief=tk.FLAT, padx=10, pady=5).pack(side=tk.LEFT, padx=5, pady=10)
        
        # Canvas with gradient background
        self.canvas = tk.Canvas(left_panel, bg='#ecf0f1', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind('<Button-1>', self.canvas_click)
        
        # Right panel for stack/queue visualization
        right_panel = tk.Frame(main_container, bg='#34495e', width=250)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH)
        right_panel.pack_propagate(False)
        
        # Data structure display
        tk.Label(right_panel, text="Data Structure", bg='#34495e', fg='white', 
                font=('Arial', 14, 'bold')).pack(pady=10)
        
        self.ds_frame = tk.Frame(right_panel, bg='#2c3e50')
        self.ds_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.ds_canvas = tk.Canvas(self.ds_frame, bg='#2c3e50', highlightthickness=0)
        self.ds_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Legend
        legend_frame = tk.Frame(right_panel, bg='#34495e')
        legend_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(legend_frame, text="Legend:", bg='#34495e', fg='white', 
                font=('Arial', 11, 'bold')).pack(anchor=tk.W)
        
        self.create_legend_item(legend_frame, '#3498db', "Unvisited")
        self.create_legend_item(legend_frame, '#f39c12', "Current")
        self.create_legend_item(legend_frame, '#27ae60', "Visited")
        self.create_legend_item(legend_frame, '#e74c3c', "In Stack/Queue")
        
        # Status bar
        self.status_label = tk.Label(self.root, text="Click 'Add Node' to start building your graph", 
                                     bg='#34495e', fg='white', font=('Arial', 10), 
                                     anchor=tk.W, padx=10, height=2)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
        
    def create_legend_item(self, parent, color, text):
        item = tk.Frame(parent, bg='#34495e')
        item.pack(fill=tk.X, pady=2)
        
        canvas = tk.Canvas(item, width=20, height=20, bg='#34495e', highlightthickness=0)
        canvas.pack(side=tk.LEFT, padx=5)
        canvas.create_oval(2, 2, 18, 18, fill=color, outline='white', width=2)
        
        tk.Label(item, text=text, bg='#34495e', fg='white', font=('Arial', 9)).pack(side=tk.LEFT)
        
    def add_node_mode(self):
        self.mode = 'add_node'
        self.status_label.config(text="🖱️ Click anywhere on canvas to add a node")
        
    def add_edge_mode(self):
        if len(self.nodes) < 2:
            messagebox.showwarning("Warning", "Need at least 2 nodes to create an edge")
            return
        self.mode = 'add_edge'
        self.first_node_for_edge = None
        self.status_label.config(text="🖱️ Click on the first node to start creating an edge")
        
    def canvas_click(self, event):
        if self.traversal_active:
            return
            
        if self.mode == 'add_node':
            self.add_node(event.x, event.y)
        elif self.mode == 'add_edge':
            self.select_node_for_edge(event.x, event.y)
            
    def add_node(self, x, y):
        # Check if too close to existing nodes
        for node_id, (nx, ny) in self.nodes.items():
            if math.sqrt((x - nx)**2 + (y - ny)**2) < 60:
                self.status_label.config(text="⚠️ Too close to existing node! Try placing it farther away")
                return
                
        node_id = self.node_counter
        self.nodes[node_id] = (x, y)
        self.node_counter += 1
        self.draw_graph()
        self.status_label.config(text=f"✅ Added node {node_id}")
        
    def select_node_for_edge(self, x, y):
        clicked_node = None
        for node_id, (nx, ny) in self.nodes.items():
            if math.sqrt((x - nx)**2 + (y - ny)**2) <= 25:
                clicked_node = node_id
                break
                
        if clicked_node is None:
            return
            
        if self.first_node_for_edge is None:
            self.first_node_for_edge = clicked_node
            self.status_label.config(text=f"✓ Selected node {clicked_node}. Now click on the second node")
        else:
            if clicked_node == self.first_node_for_edge:
                self.status_label.config(text="⚠️ Cannot create self-loop! Select a different node")
                return
                
            if (self.first_node_for_edge, clicked_node) not in self.edges and \
               (clicked_node, self.first_node_for_edge) not in self.edges:
                self.edges.append((self.first_node_for_edge, clicked_node))
                self.draw_graph()
                self.status_label.config(text=f"✅ Created edge: {self.first_node_for_edge} ↔ {clicked_node}")
            else:
                self.status_label.config(text="⚠️ Edge already exists!")
            self.first_node_for_edge = None
            
    def draw_graph(self, visited_nodes=None, current_node=None, in_structure=None):
        self.canvas.delete('all')
        
        if visited_nodes is None:
            visited_nodes = set()
        if in_structure is None:
            in_structure = set()
        
        # Draw edges with shadows
        for node1, node2 in self.edges:
            x1, y1 = self.nodes[node1]
            x2, y2 = self.nodes[node2]
            
            # Shadow
            self.canvas.create_line(x1+2, y1+2, x2+2, y2+2, width=3, fill='#bdc3c7', 
                                   smooth=True, tags='edge')
            # Main edge
            self.canvas.create_line(x1, y1, x2, y2, width=3, fill='#7f8c8d', 
                                   smooth=True, tags='edge')
            
        # Draw nodes with enhanced styling
        for node_id, (x, y) in self.nodes.items():
            # Determine color
            if node_id == current_node:
                color = '#f39c12'  # Orange for current
                outline = '#d68910'
            elif node_id in visited_nodes:
                color = '#27ae60'  # Green for visited
                outline = '#1e8449'
            elif node_id in in_structure:
                color = '#e74c3c'  # Red for in stack/queue
                outline = '#c0392b'
            else:
                color = '#3498db'  # Blue for unvisited
                outline = '#2980b9'
            
            # Shadow
            self.canvas.create_oval(x-23, y-23, x+23, y+23, fill='#95a5a6', 
                                   outline='', tags='node')
            
            # Main circle with gradient effect
            self.canvas.create_oval(x-25, y-25, x+25, y+25, fill=color, 
                                   outline=outline, width=3, tags='node')
            
            # Inner highlight
            self.canvas.create_oval(x-20, y-20, x-10, y-10, fill='white', 
                                   outline='', tags='node', stipple='gray50')
            
            # Node label
            self.canvas.create_text(x, y, text=str(node_id), 
                                   font=('Arial', 14, 'bold'), 
                                   fill='white', tags='node')
    
    def draw_arrow(self, x1, y1, x2, y2, color='#e74c3c', width=4):
        # Calculate arrow direction
        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx*dx + dy*dy)
        
        if length == 0:
            return
            
        # Normalize
        dx /= length
        dy /= length
        
        # Shorten to not overlap nodes
        start_x = x1 + dx * 30
        start_y = y1 + dy * 30
        end_x = x2 - dx * 30
        end_y = y2 - dy * 30
        
        # Draw shadow
        self.canvas.create_line(start_x+2, start_y+2, end_x+2, end_y+2, 
                               width=width, fill='#34495e', arrow=tk.LAST,
                               arrowshape=(16, 20, 6), tags='traversal')
        
        # Draw main arrow
        self.canvas.create_line(start_x, start_y, end_x, end_y, 
                               width=width, fill=color, arrow=tk.LAST,
                               arrowshape=(16, 20, 6), tags='traversal')
        
    def build_adjacency_list(self):
        adj = {node_id: [] for node_id in self.nodes.keys()}
        for node1, node2 in self.edges:
            adj[node1].append(node2)
            adj[node2].append(node1)
        return adj
        
    def perform_dfs(self):
        if not self.nodes:
            messagebox.showwarning("Warning", "No nodes in graph")
            return
            
        if self.traversal_active:
            return
            
        self.clear_traversal()
        start_node = min(self.nodes.keys())
        adj = self.build_adjacency_list()
        
        self.traversal_active = True
        self.status_label.config(text="🔍 DFS Traversal in progress...")
        
        visited = set()
        stack = [start_node]
        traversal_order = []
        parent = {start_node: None}
        
        def animate_step():
            if not stack:
                self.traversal_active = False
                self.status_label.config(text=f"✅ DFS Complete: {' → '.join(map(str, traversal_order))}")
                return
                
            current = stack.pop()
            
            if current in visited:
                self.root.after(self.animation_speed, animate_step)
                return
                
            visited.add(current)
            traversal_order.append(current)
            
            # Draw arrow from parent
            if parent[current] is not None:
                x1, y1 = self.nodes[parent[current]]
                x2, y2 = self.nodes[current]
                self.draw_arrow(x1, y1, x2, y2, color='#9b59b6')
            
            # Add unvisited neighbors to stack in reverse order
            neighbors = sorted([n for n in adj[current] if n not in visited], reverse=True)
            for neighbor in neighbors:
                if neighbor not in parent:
                    parent[neighbor] = current
                    stack.append(neighbor)
            
            # Update visualization
            self.draw_graph(visited, current, set(stack))
            self.draw_stack(stack, current)
            
            # Draw existing arrows
            for node in traversal_order[:-1]:
                if parent[node] is not None:
                    x1, y1 = self.nodes[parent[node]]
                    x2, y2 = self.nodes[node]
                    self.draw_arrow(x1, y1, x2, y2, color='#9b59b6')
            
            self.root.after(self.animation_speed, animate_step)
        
        animate_step()
    
    def perform_bfs(self):
        if not self.nodes:
            messagebox.showwarning("Warning", "No nodes in graph")
            return
            
        if self.traversal_active:
            return
            
        self.clear_traversal()
        start_node = min(self.nodes.keys())
        adj = self.build_adjacency_list()
        
        self.traversal_active = True
        self.status_label.config(text="🌊 BFS Traversal in progress...")
        
        visited = set([start_node])
        queue = deque([start_node])
        traversal_order = []
        parent = {start_node: None}
        
        def animate_step():
            if not queue:
                self.traversal_active = False
                self.status_label.config(text=f"✅ BFS Complete: {' → '.join(map(str, traversal_order))}")
                return
                
            current = queue.popleft()
            traversal_order.append(current)
            
            # Draw arrow from parent
            if parent[current] is not None:
                x1, y1 = self.nodes[parent[current]]
                x2, y2 = self.nodes[current]
                self.draw_arrow(x1, y1, x2, y2, color='#1abc9c')
            
            # Add unvisited neighbors to queue
            for neighbor in sorted(adj[current]):
                if neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    queue.append(neighbor)
            
            # Update visualization
            self.draw_graph(set(traversal_order), current, set(queue))
            self.draw_queue(list(queue), current)
            
            # Draw existing arrows
            for node in traversal_order[:-1]:
                if parent[node] is not None:
                    x1, y1 = self.nodes[parent[node]]
                    x2, y2 = self.nodes[node]
                    self.draw_arrow(x1, y1, x2, y2, color='#1abc9c')
            
            self.root.after(self.animation_speed, animate_step)
        
        animate_step()
    
    def draw_stack(self, stack, current):
        self.ds_canvas.delete('all')
        
        # Title
        self.ds_canvas.create_text(125, 20, text="STACK (DFS)", 
                                  font=('Arial', 12, 'bold'), fill='white')
        self.ds_canvas.create_text(125, 40, text="Last In, First Out", 
                                  font=('Arial', 9), fill='#95a5a6')
        
        # Draw stack items from bottom to top
        y_pos = 450
        box_height = 40
        box_width = 150
        
        for i, node in enumerate(reversed(stack)):
            # Box
            self.ds_canvas.create_rectangle(50, y_pos, 50 + box_width, y_pos + box_height,
                                          fill='#e74c3c', outline='#c0392b', width=2)
            self.ds_canvas.create_text(125, y_pos + 20, text=f"Node {node}",
                                     font=('Arial', 11, 'bold'), fill='white')
            
            if i == len(stack) - 1:
                self.ds_canvas.create_text(210, y_pos + 20, text="← TOP",
                                         font=('Arial', 9, 'bold'), fill='#f39c12')
            
            y_pos -= box_height + 5
    
    def draw_queue(self, queue, current):
        self.ds_canvas.delete('all')
        
        # Title
        self.ds_canvas.create_text(125, 20, text="QUEUE (BFS)", 
                                  font=('Arial', 12, 'bold'), fill='white')
        self.ds_canvas.create_text(125, 40, text="First In, First Out", 
                                  font=('Arial', 9), fill='#95a5a6')
        
        # Draw queue items from front to back
        y_pos = 80
        box_height = 40
        box_width = 150
        
        for i, node in enumerate(queue):
            # Box
            self.ds_canvas.create_rectangle(50, y_pos, 50 + box_width, y_pos + box_height,
                                          fill='#e74c3c', outline='#c0392b', width=2)
            self.ds_canvas.create_text(125, y_pos + 20, text=f"Node {node}",
                                     font=('Arial', 11, 'bold'), fill='white')
            
            if i == 0:
                self.ds_canvas.create_text(15, y_pos + 20, text="FRONT →",
                                         font=('Arial', 9, 'bold'), fill='#f39c12')
            
            y_pos += box_height + 5
    
    def clear_traversal(self):
        self.canvas.delete('traversal')
        self.ds_canvas.delete('all')
        self.draw_graph()
        self.traversal_active = False
        self.status_label.config(text="Graph reset. Ready for new traversal")
        
    def clear_graph(self):
        self.nodes = {}
        self.edges = []
        self.node_counter = 0
        self.canvas.delete('all')
        self.ds_canvas.delete('all')
        self.traversal_active = False
        self.status_label.config(text="Graph cleared. Start fresh!")

if __name__ == "__main__":
    root = tk.Tk()
    app = GraphVisualizer(root)
    root.mainloop()