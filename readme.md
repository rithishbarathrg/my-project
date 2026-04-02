🔍 Advanced Port Scanner (Python GUI)

This is a simple port scanner with a GUI that I built using Python.
It scans a target (IP or domain), checks which ports are open, and even tries to grab basic banner info from services.

It’s mainly for learning and practice in networking / ethical hacking.

🚀 What it can do
Scan a range of ports (you choose)
Detect some common services (like HTTP, SSH, etc.)
Try banner grabbing (not always perfect, but works sometimes)
Run scans faster using multithreading
Simple GUI (Tkinter, nothing fancy but gets the job done)
Show progress while scanning
Stop scan anytime
Save results as .txt or .csv
🛠️ Requirements

Nothing special:

Python 3.x
Works with default libraries (no pip install needed)
▶️ Running the project

Just run the Python file:

python scanner.py

That’s it.

🧑‍💻 How to use
Enter a target (IP or website)
Give port range (or just click Quick Scan for 1–1024)
Choose speed:
Slow → more stable
Normal → balanced
Fast → can be aggressive
Hit Start

You’ll see open ports appearing in the box below.

📊 Example (sample output)
Target: 192.168.1.1 (192.168.1.1)

[+] 80 (HTTP) → Apache
[+] 443 (HTTPS) → nginx
[+] 22 (SSH) → OpenSSH

Scan Complete
⚙️ Notes (important)
Banner grabbing depends on the service — sometimes you’ll just see "No Banner"
Fast mode uses a lot of threads, so:
it may be heavy on system/network
some targets may block you
⚠️ Legal warning (serious)

Use this only on:

Your own systems
Labs / practice environments

Don’t scan random servers on the internet. That can get you into trouble.

💡 Why I made this

I’m learning:

Networking basics
Port scanning
Cybersecurity tools

So this project is more like a practice tool than a production-level scanner.

🔧 Things I might add later
Better service detection
OS fingerprinting
Dark mode UI
More clean output formatting
Maybe vulnerability checks (not sure yet)
👨‍💻 Author

Made as part of my learning journey in ethical hacking & security