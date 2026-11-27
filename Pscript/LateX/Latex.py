import os.path
import re
from latexmain import *

#%%
foldername = ["Correlation"]
execindicies = [[37]] 

tcorrel = [-1]


#%%Hidden parameters
#Reminder: L1 is the width of the system, L2 is the lenght of the system
L1 = -1
L2 = -1
nu = -1
dim = [2]
ncifras = [1]
nbins = 11
nbfile = 1
casetab = [0]
nbava = -1
bccond = -1
zpar = -1
zmpar = -1
stddev = -1
nshape = -1
iniava = -1
deltaava = -1
sampleava = -1
avgava = -1
nl = -1
nbline = -1

corrlen = -1

#%%*******************FUNCTIONS***********************
def preambule(*packages):
    p = ""
    for i in packages:
        p = p+"\\usepackage{"+i+"}\n"
    return p

def insertfigure(name, dim1):
    fig =''
    """ fig = "\\begin{figure}[h] \n  \\centering\n" """
    fig += f"\\includegraphics[width={dim1}\\textwidth]{{{name}}}\n  \\centering\n"
    """ fig += "\end{figure}\n" """
    return fig

def insertfigure2(name, w):
    fig = ''
    """ fig = "\\begin{figure}[h] \n  \\centering\n" """
    """ w = 0.9/len(name)  """
    for i in range(len(name)):
        fig +="  \\begin{subfigure}{"+f"{w[i]:.2f}"+"\\textwidth}\n    \\centering\n"
        fig +="    \\includegraphics[width=0.9\\textwidth]{" + f"{name[i]}" + "}\n"
        fig +="  \\end{subfigure}\n"
    """ fig+= "\end{figure}\n" """
    return fig

def insertfigure3(name, w):
    fig = ''
    """ fig = "\\begin{figure}[h] \n  \\centering\n" """
    """ w = 0.9/len(name)  """
    for i in range(len(name)):
        fig +="  \\begin{subfigure}{"+f"{w[i]:.2f}"+"\\textwidth}\n    \\centering\n"
        for j in range(len(name[i])):
            fig +="    \\includegraphics[width=0.9\\textwidth]{" + f"{name[i][j]}" + "}\n"
        fig +="  \\end{subfigure}\n"
    """ fig+= "\end{figure}\n" """
    return fig

#%%******************INIT LATEX*******************
start = "\\documentclass[8pt]{extarticle}\n\\usepackage[utf8]{inputenc}\n"
start = start+preambule('amsmath','amsfonts', 'amssymb','lmodern','babel','graphicx', 'subcaption', 'lipsum', 'tikz', 'geometry')
start += '\\geometry{left = 2cm, right = 2cm, top = 2cm, bottom = 2cm}\n\n'
start = start+"\n\\begin{document}\n\n \n\\tiny\n\n"
end = "\n\\end{document}"    

#%%******************TEMPLATE*********************
template = "\\section{TEMPLATE}\n\n"
template += "\\begin{center}\n"
template += "\\begin{tikzpicture}\n "
template += "  \\draw (0,0) rectangle (17,3);\n  \\node at (8, 1.5) {\\fontsize{10}{8}\\selectfont Parameters};\n"
template += "\\end{tikzpicture}\n\n \\vspace{0.3cm}\n\n"
template += "\\end{center}\n"
template += "\\begin{center}\n"
template += "\\begin{tikzpicture}\n"
template += "  \\draw (6,1) rectangle (9,4);\n  \\node at (7.5, 1.5) {PDF avalanche size};\n"
template += "  \\draw (11,0) rectangle (19,1.5);\n  \\node at (14, 0.7) {Last snapshot and sideview};\n"
template += "  \\draw (11,1.6) rectangle (19,3.1);\n  \\node at (14, 2.3) {Shape of the last 100 events};\n"
template += "  \\draw (11,3.2) rectangle (19,4.7);\n  \\node at (14, 3.9){Position of the last 100 events};\n"
template += "\\end{tikzpicture}\n"
template += "\\end{center}\n"
template += "\\begin{center}\n"
template += "\\begin{tikzpicture}\n "
template += "  \\draw (0,0) rectangle (17,2);\n  \\node at (8, 1) {\\fontsize{10}{8}\\selectfont Snapshots};\n"
template += "\\end{tikzpicture}\n\n \\vspace{0.3cm}\n\n"
template += "\\end{center}\n"
template += "\\begin{center}\n"
template += "\\begin{tikzpicture}\n"
template += "  \\draw (6,0) rectangle (9,3);\n  \\node at (7.5, 1.5) {Correlation function};\n"
template += "  \\draw (11,0) rectangle (14,3);\n  \\node at (12.5, 1.5) {Correlation lenght};\n"
template += "  \\draw (16,0) rectangle (19,3);\n  \\node at (17.5, 1.5){PDF propagation time};\n"
template += "\\end{tikzpicture}\n"
template += "\\begin{tikzpicture}\n"
template += "  \\draw (6,0) rectangle (9,3);\n  \\node at (7.5, 1.5) {PDF Nb ava when dz = 1};\n"
template += "  \\draw (11,0) rectangle (14,3);\n  \\node at (12.5, 1.5) {PDF Energy between avalanches};\n"
template += "  \\draw (16,0) rectangle (19,3);\n  \\node at (17.5, 1.5){PDF Energy lost};\n"
template += "\\end{tikzpicture}\n"
template += "\\end{center}\n"

template += "\n\\newpage\n\n"

#%%*******************INITIALIZE******************

brutpath = "/home/kduplat/Documents/Data/Brut"

for i, project in enumerate(foldername):
    
    index = project[:2]
    projectpath = f"{brutpath}/{project}"
    rapportpath = f"/home/kduplat/Documents/Data/Rapport/{project}"
    if not os.path.exists(f"{rapportpath}") and not os.path.isdir(f"{rapportpath}"):
        os.mkdir(rapportpath)
    
    for exec in execindicies[i]:
        #We are looking for the number of folder with the name we want
        pattern = re.compile(f"^{re.escape(projectpath)}/{re.escape(index)}{exec}+n\d+$")
        pattern = re.compile(pattern)
        
        elements = os.listdir(projectpath)
        elements = sorted(elements, key = extract_nb2)
        folders = []
        nsimu = []
        for element in elements:
            completpath = os.path.join(projectpath, element)
            if os.path.isdir(completpath) and pattern.match(completpath):
                folders.append(element)
                match = re.findall(r'\d+', element)
                nsimu.append(int(match[1]))
        
        if len(folders) == 0:
            print(f"No exec with the number {exec} in project {project}")
            continue
        
        body = ''
        
        rapportfolderpath = f"{rapportpath}/{index}{exec}"
            
        if not os.path.exists(f"{rapportfolderpath}") and not os.path.isdir(f"{rapportfolderpath}"): os.mkdir(rapportfolderpath)
        if not os.path.exists(f'{rapportfolderpath}/corr'): os.mkdir(f'{rapportfolderpath}/corr')
        if not os.path.exists(f'{rapportfolderpath}/distrib'): os.mkdir(f'{rapportfolderpath}/distrib')
        if not os.path.exists(f'{rapportfolderpath}/figsnap'): os.mkdir(f'{rapportfolderpath}/figsnap')
        if not os.path.exists(f'{rapportfolderpath}/position'): os.mkdir(f'{rapportfolderpath}/position')
        if not os.path.exists(f'{rapportfolderpath}/shape'): os.mkdir(f'{rapportfolderpath}/shape')
        if not os.path.exists(f'{rapportfolderpath}/simutime'): os.mkdir(f'{rapportfolderpath}/simutime')
        if not os.path.exists(f'{rapportfolderpath}/timebava'): os.mkdir(f'{rapportfolderpath}/timebava')
        if not os.path.exists(f'{rapportfolderpath}/corrlength'): os.mkdir(f'{rapportfolderpath}/corrlength')
        if not os.path.exists(f'{rapportfolderpath}/corrlengthfit'): os.mkdir(f'{rapportfolderpath}/corrlengthfit')
        if not os.path.exists(f'{rapportfolderpath}/snapandside'): os.mkdir(f'{rapportfolderpath}/snapandside')
        if not os.path.exists(f'{rapportfolderpath}/Eavaslope'): os.mkdir(f'{rapportfolderpath}/Eavaslope')
        if not os.path.exists(f'{rapportfolderpath}/PDFNava'): os.mkdir(f'{rapportfolderpath}/PDFNava')
        if not os.path.exists(f'{rapportfolderpath}/PDFtbava'): os.mkdir(f'{rapportfolderpath}/PDFtbava')
        if not os.path.exists(f'{rapportfolderpath}/Edissip'): os.mkdir(f'{rapportfolderpath}/Edissip')
        if not os.path.exists(f'{rapportfolderpath}/Density'): os.mkdir(f'{rapportfolderpath}/Density')
            
        
        for nf, folder in enumerate(folders):
            L1,L2,nu,nbava,bccond,zpar,zmpar,stddev,nshape,iniava,deltaava,sampleava,avgava,nl,nbline,corrlen= -1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1

            dim = [2]
            ncifras = [1]
            nbfile = 1
            casetab = [0]
            
            print(f'folder {folder}')
            bodypara1, bodypara2, bodypara3, bodypara4= '', '', '', ''
            body += '\\noindent '
            

            folderpath = f"{projectpath}/{folder}"
            with open(f"{folderpath}/Para_used.par") as f:
                for line in f :
                    
                    match = re.match(r'(\d+)   # L1     :lattice size x1', line)
                    if match:
                        L1 = int(match.group(1))
                        bodypara1 += f"L1 : {L1}\\\ \n"
                        continue
                        
                    match = re.match(r'(\d+)   # L2     :lattice size x2', line)
                    if match:
                        L2 = int(match.group(1))
                        bodypara1 += f"L2 : {L2}\\\ \n"
                        continue
                        
                    match = re.match(r'(\d+(\.\d+)?)   # nu    : dissipation', line)
                    if match:
                        nu = float(match.group(1))
                        bodypara1 += f"Nu : {nu}\\\ \n"  
                        continue
                        
                    match = re.match(r'(\d+(\.\d+)?(?:[eE][+-]?\d+)?)\s*#navmax\s*:\s*maximum number of avalanches', line)
                    if match:
                        nbava = float(match.group(1))  
                        bodypara1 += f"Nav max : {nbava:.0e}\\\ \n" 
                        continue
                        
                    match = re.match(r'(\d+)    #bcmode: boundary condition mode', line)
                    if match:
                        bccond = int(match.group(1))          
                        if bccond == 0:
                            bodypara2 += "Bc: Periodic.\\\ \n"
                        elif bccond == 1:
                            bodypara2 += "Bc:   x2 : periodic, x1 : open.\\\ \n"
                        elif bccond == 2: 
                            bodypara2 += "Bc:   x2 : periodic, x1 = L1 : open, x1 = 0 : reflective.\\\ \n"
                        else:
                            raise ValueError("Boundary conditions found but no matching mode")
                        continue

                    match = re.match(r'(\d+)   #zmode     :mode   initializing  z value', line)
                    if match:
                        zpar = int(match.group(1))
                        if zpar == 0:
                            bodypara2 += "Sites initialized at 0.\\\ \n"
                        elif zpar == 1:
                            bodypara2 += "Sites initialized at a random value between 0 and 1.\\\ \n"
                        elif zpar == 3:
                            bodypara2 += "Sites initialized at a random value between 0 and its threshold value.\\\ \n"
                        else:
                            raise ValueError("zpar found but no matching mode")
                        continue
                        
                    
                    match = re.match(r'(\d+)   #zmmode     :mode   renewing threshold', line)
                    if match:
                        zmpar = int(match.group(1))
                        if zmpar == 0:
                            bodypara3 += "Threshold renewal: set to a random value between 0 and 1. "
                        elif zmpar == 1:
                            bodypara3 += "Threshold renewal: set to a random value between 0.9 and 1.1. "
                        elif zmpar == 3:
                            bodypara3 += "Threshold renewal: set to a random value following a Gaussian. "
                        elif zmpar == 4:
                            bodypara3 += "Threshold renewal: fixed at 1. "
                        else : 
                            raise ValueError("zmpar found but no matching mode")
                        continue
                    
                    match = re.match(r'(\d+(\.\d+)?(?:[eE][+-]?\d+)?)   #zmpar  : parameter ...', line)
                    if match :
                        stddev = float(match.group(1))
                        bodypara3 += f"Std : {stddev}\\\ \n"
                        continue
                        
                    match = re.match(r'(\d+)    #Nb of avalanches where we want to see their shape', line)
                    if match:
                        nshape = int(match.group(1))
                        continue
                    
                    match = re.match(r'(\d+(\.\d+)?(?:[eE][+-]?\d+)?)  (\d+(\.\d+)?(?:[eE][+-]?\d+)?)  (\d+(\.\d+)?(?:[eE][+-]?\d+)?)  (\d+(\.\d+)?(?:[eE][+-]?\d+)?)    #Correlation  : ini ava, delta ava, nb ava, delta avg', line)
                    if match:
                        iniava = float(match.group(1))
                        deltaava = float(match.group(3))
                        sampleava = float(match.group(5))
                        avgava = float(match.group(7))
                        continue
                    
                    match =  re.match(r'(\d+)  (\d+)    # Correlation: nb of position, nb of line to avg', line)
                    if match:
                        nl = int(match.group(1))
                        nbline = int(match.group(2))
                        continue
                
                    
            if nbava == -1: raise ValueError("No maximum number of avalanche found")
            if nu == -1: raise ValueError("No dissipation found")       
            if bccond == -1: raise ValueError("No boundary condition found")
            if zpar == -1: raise ValueError("No z parameter found")
            if zmpar == -1: raise ValueError("No threshold parameter found")
            if stddev == -1: raise ValueError("No stddev parameter found")
            if nshape == -1: raise ValueError("No nshape found")
            if iniava == -1: raise ValueError("No iniava found")
            if deltaava == -1: raise ValueError("No deltaava found")
            if nl == -1: raise ValueError("No nl found")
            if nbline == -1: raise ValueError("No nbline found")
            if sampleava == -1: raise ValueError("No sampleava found")
            if avgava == -1: raise ValueError("No avgava found")
            
            bodypara4 += f'Correlation computed every {deltaava} avalanches starting from {iniava} averaged on {avgava} in a sample of {sampleava} avalanches and {nbline} lines. \\\ \n'
                       
            
            f.close()
            
            body += bodypara1 + bodypara2 + bodypara3 + bodypara4
            """ body += "Toppling site gives its energy to its four neighbour and is reset to 0.\n\n" """

#%%*******************MAIN FUNCTIONS******************
            Avalanche = []
            if os.path.exists(f'{folderpath}/Avalanche_outputB.gz'):
                Avalanche = read_gz_with_pandas(f'{folder}/Avalanche_outputB.gz')
            elif os.path.exists(f'{folderpath}/Avalanche_outputB.txt'):
                Avalanche = np.loadtxt(f'{folderpath}/Avalanche_outputB.txt', comments= '#')
            else:
                print('No Avalanche_outputB found')
                exit()
            
            body += PDF(Avalanche, rapportfolderpath, L1, L2, nbins, nsimu[nf])
            
            
            shapeava(folderpath, rapportfolderpath, L1, L2, nu, nshape, nsimu[nf])
            posava(folderpath, rapportfolderpath, L1, L2, nshape, nsimu[nf])
            snapshots(folderpath, rapportfolderpath, L1, L2, nsimu[nf])
            propatime(folderpath, Avalanche, rapportfolderpath, L1, L2, nbins, nsimu[nf])
            
            
            corrlen, avg = corrlength(folderpath, rapportfolderpath, iniava, deltaava, nbava, nsimu[nf], L2)
            corrlengthfit(folderpath, rapportfolderpath, L2, iniava, deltaava, nbava, nsimu[nf], corrlen)
            correlation(folderpath, rapportfolderpath, tcorrel, L1, L2, nbava, nl, iniava, deltaava, nsimu[nf], corrlen)
            """ Eavaslope(folderpath, rapportfolderpath, Avalanche, nsimu[nf]) """
            PDFNava(Avalanche, rapportfolderpath, L1, L2, nsimu[nf])
            PDFtbava(Avalanche, rapportfolderpath, L1, L2, nbins, nsimu[nf])
            PDFEdissip(Avalanche, rapportfolderpath, nbins, nsimu[nf])

            
            body += "\\begin{figure}[h] \n  \\centering\n"
            names = [[f"{rapportfolderpath}/distrib/distrib{nsimu[nf]}.pdf"], 
                     [f"{rapportfolderpath}/position/position{nsimu[nf]}.pdf", 
                     f"{rapportfolderpath}/shape/shape{nsimu[nf]}.pdf", 
                     f'{rapportfolderpath}/snapandside/snapandside{nsimu[nf]}.pdf']]
            w = [0.3, 0.6]
            body += insertfigure3(names,w)
            body += insertfigure(f"{rapportfolderpath}/figsnap/figsnap{nsimu[nf]}.pdf", 0.99)
            """ body += insertfigure(f'{rapportfolderpath}/snapandside/snapandside{nsimu[nf]}.pdf', 0.32) """
            names = [f"{rapportfolderpath}/corr/corr{nsimu[nf]}.pdf",  
                     f"{rapportfolderpath}/corrlengthfit/corrlengthfit{nsimu[nf]}.pdf"]
            w = [0.3, 0.3]
            
            body += insertfigure2(names, w)
            
            w = [0.3, 0.3, 0.3]
            names = [f'{rapportfolderpath}/PDFNava/PDFNava{nsimu[nf]}.pdf', 
                     f'{rapportfolderpath}/PDFtbava/PDFtbava{nsimu[nf]}.pdf', 
                     f"{rapportfolderpath}/timebava/timebava{nsimu[nf]}.pdf"]
            body += insertfigure2(names, w)
            body += "\end{figure}\n"
            body += "\\newpage \n\n"
            
            
#%% WRITE THE LATEX FILE
        container = start + template + body + end
        filename = f"{rapportfolderpath}/Rapport{index}{exec}.tex"
        if os.path.exists(filename):
            os.remove(filename)
        file = open(filename,"x") # "x" pour la création et l'écriture
        file.write(container)
        file.close()
        
        instructions = f"pdflatex -output-directory={rapportfolderpath} " + filename#"
        os.system(instructions)
"""         readpdf = filename + ".pdf"
        os.system(readpdf) """
    



    
    
