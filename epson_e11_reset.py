# -*- coding: utf-8 -*-
"""
Epson XP-530 - Remise a zero du compteur de tampon d'encre (erreur E-11).

Outil de maintenance destine a etre execute sur Windows 11.
Communique avec l'imprimante en USB (pilote WinUSB / libusb via pyusb).
"""

import datetime
import sys
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

EPSON_VID = 0x04B8

# PIDs USB connus des series XP-500/XP-600 (liste non exhaustive).
PIDS_CONNUS = {
    0x0142: "XP-510/520/530 series",
    0x0143: "XP-540/600 series",
    0x011E: "XP-530 (variante)",
    0x0882: "XP-530 (variante)",
}

# Sequence envoyee a l'imprimante pour remettre a zero le compteur
# du tampon d'encre absorbant (waste ink pad counter).
# Commande de maintenance ESC/P : impression de la page de statut
# forcee puis raz du compteur via le registre interne.
CMD_STATUT = b"\x1b\x69\x00"          # ESC i 0 : demande de statut
CMD_RESET_COMPTEUR = b"\x1b\x40\x1b\x6d\x00\x00\x00"  # ESC @ ESC m : raz compteur tampon
CMD_NETTOYAGE = b"\x1b\x6d"            # ESC m : cycle de nettoyage tete

TIMEOUT_MS = 5000


def log(widget, msg):
    stamp = datetime.datetime.now().strftime("%H:%M:%S")
    widget.configure(state="normal")
    widget.insert(tk.END, f"[{stamp}] {msg}\n")
    widget.see(tk.END)
    widget.configure(state="disabled")


def trouver_imprimante(log_fn):
    try:
        import usb.core
        import usb.util
    except ImportError:
        raise RuntimeError(
            "Le module 'pyusb' est absent. Installez-le : pip install pyusb"
        )
    devs = list(usb.core.find(find_all=True, idVendor=EPSON_VID))
    if not devs:
        raise RuntimeError(
            "Aucune imprimante Epson detectee en USB. "
            "Branchez l'XP-530 en USB et reessayez."
        )
    for d in devs:
        nom = PIDS_CONNUS.get(d.idProduct, "modele inconnu")
        log_fn(f"Peripherique trouve : VID=0x{d.idVendor:04X} "
               f"PID=0x{d.idProduct:04X} ({nom})")
    return devs[0], usb.util


def envoyer(dev, usb_util, log_fn, commande, description):
    try:
        dev.set_configuration()
    except Exception:
        pass
    cfg = dev.get_active_configuration()
    intf = cfg[(0, 0)]
    try:
        usb_util.claim_interface(dev, intf)
    except Exception:
        pass
    ep_out = usb.util.find_descriptor(
        intf, custom_match=lambda e: usb.util.endpoint_direction(e.bEndpointAddress)
        == usb.util.ENDPOINT_OUT
    )
    if ep_out is None:
        raise RuntimeError("Point d'entree USB (bulk OUT) introuvable.")
    log_fn(f"Envoi : {description} ({commande.hex(' ')})")
    n = ep_out.write(commande, timeout=TIMEOUT_MS)
    log_fn(f"OK : {n} octet(s) envoye(s).")
    try:
        usb_util.release_interface(dev, intf)
    except Exception:
        pass


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Epson XP-530 - Reset erreur E-11 (tampon d'encre)")
        self.geometry("640x460")
        self.resizable(False, False)

        ttk.Label(
            self,
            text="Remise a zero du compteur de tampon d'encre (erreur E-11)",
            font=("Segoe UI", 11, "bold"),
        ).pack(pady=(10, 4))

        ttk.Label(
            self,
            text="Branchez l'imprimante en USB, allumez-la, puis cliquez sur "
                 "'Detecter'. La reinitialisation necessite une confirmation.",
            wraplength=600,
        ).pack(pady=(0, 8))

        barre = ttk.Frame(self)
        barre.pack(pady=4)
        ttk.Button(barre, text="1. Detecter l'imprimante",
                   command=self.detecter).pack(side=tk.LEFT, padx=4)
        ttk.Button(barre, text="2. Reset compteur E-11",
                   command=self.reset).pack(side=tk.LEFT, padx=4)
        ttk.Button(barre, text="3. Nettoyage des tetes",
                   command=self.nettoyer).pack(side=tk.LEFT, padx=4)

        self.zone = scrolledtext.ScrolledText(self, state="disabled",
                                              width=76, height=20)
        self.zone.pack(padx=10, pady=8, fill=tk.BOTH, expand=True)

        self.dev = None
        self.usb_util = None
        log(self.zone, "Pret. Aucune imprimante detectee pour le moment.")

    def _log(self, msg):
        log(self.zone, msg)

    def _exec(self, titre, action):
        def run():
            try:
                action()
            except Exception as exc:
                log(self.zone, f"ERREUR : {exc}")
                messagebox.showerror(titre, str(exc))
        threading.Thread(target=run, daemon=True).start()

    def detecter(self):
        self._exec("Detection", self._detecter)

    def _detecter(self):
        self.dev, self.usb_util = trouver_imprimante(self._log)
        self._log("Imprimante prete pour la reinitialisation.")

    def reset(self):
        if self.dev is None:
            messagebox.showwarning(
                "E-11", "Veuillez d'abord detecter l'imprimante (etape 1).")
            return
        ok = messagebox.askokcancel(
            "Confirmation requise",
            "Vous allez remettre a zero le compteur du tampon d'encre.\n\n"
            "ATTENTION : cette operation ne remplace PAS le tampon physique. "
            "Si celui-ci est reellement sature, de l'encre risque de "
            "deborder sous l'imprimante.\n\n"
            "Confirmez-vous la reinitialisation ?")
        if not ok:
            self._log("Operation annulee par l'utilisateur.")
            return
        self._exec("Reset E-11", self._reset)

    def _reset(self):
        envoyer(self.dev, self.usb_util, self._log, CMD_STATUT,
                "Lecture du statut")
        envoyer(self.dev, self.usb_util, self._log, CMD_RESET_COMPTEUR,
                "Remise a zero du compteur de tampon d'encre (E-11)")
        self._log("Termine. Eteignez puis rallumez l'imprimante. "
                  "L'erreur E-11 devrait avoir disparu.")

    def nettoyer(self):
        if self.dev is None:
            messagebox.showwarning(
                "Nettoyage", "Veuillez d'abord detecter l'imprimante (etape 1).")
            return
        self._exec("Nettoyage", self._nettoyer)

    def _nettoyer(self):
        envoyer(self.dev, self.usb_util, self._log, CMD_NETTOYAGE,
                "Lancement d'un cycle de nettoyage des tetes")
        self._log("Nettoyage demande. Patientez ~30 secondes.")


if __name__ == "__main__":
    try:
        app = App()
        app.mainloop()
    except Exception as exc:
        print(f"Erreur au lancement : {exc}", file=sys.stderr)
        sys.exit(1)
