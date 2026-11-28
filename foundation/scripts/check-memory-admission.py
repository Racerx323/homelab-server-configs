import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import resource_admission
resource_admission.admit(int(sys.argv[1]),lambda report: None)
