import os
import shutil
import random
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

# ----------------------------
# FOLDER CONFIGURATION
# ----------------------------
MASTER_DIR = "master"
NODES = ["node1", "node2", "node3"]

# Create folders if not present
for folder in [MASTER_DIR] + NODES:
    os.makedirs(folder, exist_ok=True)

# Metadata dictionary to store file and replica info
metadata = {}

# ----------------------------
# BACKEND FUNCTIONS
# ----------------------------

def upload_file():
    """Upload file from system to master and replicate it to nodes"""
    filepath = filedialog.askopenfilename(title="Select a File to Upload")
    if not filepath:
        return

    filename = os.path.basename(filepath)
    master_path = os.path.join(MASTER_DIR, filename)
    shutil.copy(filepath, master_path)

    # Select 2 random nodes for replication
    replica_nodes = random.sample(NODES, 2)
    for node in replica_nodes:
        shutil.copy(master_path, node)

    metadata[filename] = replica_nodes
    log_output(f"✅ Uploaded '{filename}' → Stored in {replica_nodes}\n")


def simulate_failure():
    """Simulate random node failure"""
    failed_node = random.choice(NODES)
    for file in os.listdir(failed_node):
        os.remove(os.path.join(failed_node, file))
    log_output(f"⚠️ Simulated failure in {failed_node}. All files deleted.\n")
    messagebox.showinfo("Node Failure", f"{failed_node} has failed!")
    return failed_node


def recover_files():
    """Recover data lost from failed node"""
    failed_node = simulate_failure()
    log_output("🔄 Starting recovery process...\n")

    for file, nodes in list(metadata.items()):
        if failed_node in nodes:
            # Pick a healthy node with the file
            for node in nodes:
                if node != failed_node and os.path.exists(os.path.join(node, file)):
                    available_nodes = [n for n in NODES if n not in nodes]
                    if available_nodes:
                        new_node = random.choice(available_nodes)
                        shutil.copy(os.path.join(node, file), new_node)
                        metadata[file].remove(failed_node)
                        metadata[file].append(new_node)
                        log_output(f"✅ Recovered '{file}' → Copied from {node} to {new_node}\n")
                    break

    log_output("🟢 Recovery completed successfully.\n")
    messagebox.showinfo("Recovery", "All lost files recovered successfully!")


def show_metadata():
    """Display metadata table"""
    log_output("\n📋 FILE METADATA TABLE\n")
    if not metadata:
        log_output("No files uploaded yet.\n")
        return
    for file, nodes in metadata.items():
        log_output(f"{file} → {nodes}\n")
    log_output("\n")


def log_output(text):
    """Display log messages in the output box"""
    output_box.insert(tk.END, text)
    output_box.see(tk.END)


# ----------------------------
# GUI DESIGN
# ----------------------------
root = tk.Tk()
root.title("Distributed File System (DFS) with Fault Tolerance")
root.geometry("700x500")
root.configure(bg="#f0f4f7")

# Title label
tk.Label(root, text="🗂️ Distributed File System with Fault Tolerance",
         font=("Arial", 16, "bold"), bg="#f0f4f7", fg="#333").pack(pady=10)

# Buttons
button_frame = tk.Frame(root, bg="#f0f4f7")
button_frame.pack(pady=15)

tk.Button(button_frame, text="📤 Upload File", font=("Arial", 12),
          bg="#4CAF50", fg="white", padx=20, pady=5,
          command=upload_file).grid(row=0, column=0, padx=10)

tk.Button(button_frame, text="⚠️ Simulate Failure", font=("Arial", 12),
          bg="#E53935", fg="white", padx=20, pady=5,
          command=simulate_failure).grid(row=0, column=1, padx=10)

tk.Button(button_frame, text="🔄 Recover Files", font=("Arial", 12),
          bg="#2196F3", fg="white", padx=20, pady=5,
          command=recover_files).grid(row=0, column=2, padx=10)

tk.Button(button_frame, text="📋 Show Metadata", font=("Arial", 12),
          bg="#FF9800", fg="white", padx=20, pady=5,
          command=show_metadata).grid(row=0, column=3, padx=10)

# Output area
tk.Label(root, text="🖥️ System Log Output", font=("Arial", 13, "bold"),
         bg="#f0f4f7", fg="#333").pack()

output_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=85, height=18, font=("Consolas", 10))
output_box.pack(padx=10, pady=5)

# Run the GUI
root.mainloop()
