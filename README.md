#kalkulator linux
mkdir -p ~/.local/share/kalkulator
cp ~/Download/kalkulator.py ~/.local/kalkulator

## 2. Edit kalkulator.desktop — ganti NAMA_USER dengan nama user kamu
#    Exec=/usr/bin/python3 /home/NAMA_USER/.local/share/kalkulator/kalkulator.py

# 3. Salin ke folder aplikasi user
cp kalkulator.desktop ~/.local/share/applications/

# 4. Update database desktop entry (opsional, biasanya auto)
update-desktop-database ~/.local/share/applications/
dan kbuildsycoca6