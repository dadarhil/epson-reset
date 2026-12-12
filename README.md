# Epson XP-530 — Reset de l'erreur E-11 (tampon d'encre en fin de vie)

Logiciel de maintenance pour Windows 11 qui remet à zéro le compteur du
tampon d'encre absorbant d'une Epson XP-530 connectée en USB, afin de faire
disparaître l'erreur **E-11**.

## Avertissement important

L'erreur E-11 signifie que le **tampon d'encre physique** (waste ink pad)
est considéré comme saturé. Remettre le compteur à zéro **ne remplace pas
le tampon**. Si celui-ci est réellement plein, de l'encre peut déborder
sous l'imprimante. La solution durable consiste à faire remplacer le tampon
par un professionnel, puis à réinitialiser le compteur.

## Prérequis (PC Windows 11)

1. Python 3.11 ou supérieur installé (https://www.python.org/downloads/).
2. L'imprimante XP-530 branchée en USB et allumée.
3. Le pilote **WinUSB** (ou libusb) installé sur le périphérique imprimante :
   - Ouvrir **Zadig** (https://zadig.akeo.ie/), Options → List All Devices,
     sélectionner l'Epson XP-530, choisir le pilote `WinUSB`, cliquer sur
     **Replace Driver**.

## Compilation en .exe

Ouvrir `cmd` dans ce dossier et exécuter :

```
build_exe.bat
```

L'exécutable `dist\Epson_E11_Reset_XP530.exe` est alors généré. Copiez-le
sur le PC Windows 11, branchez l'imprimante et lancez-le **en tant
qu'administrateur**.

## Utilisation

1. Cliquez sur **1. Detecter l'imprimante** (elle doit apparaître dans le journal).
2. Cliquez sur **2. Reset compteur E-11** et confirmez l'avertissement.
3. Éteignez puis rallumez l'imprimante : l'erreur E-11 doit avoir disparu.
4. Le bouton **3. Nettoyage des têtes** lance un cycle de nettoyage si des
   traits manquent après la réinitialisation.

## Remarque technique

La séquence envoyée (`CMD_RESET_COMPTEUR` dans `epson_e11_reset.py`) est la
commande de maintenance ESC/P de remise à zéro du compteur. Si votre firmware
la refuse, la méthode garantie reste le **programme d'ajustement officiel
Epson** (Adjustment Program) delivered par le support Epson.
