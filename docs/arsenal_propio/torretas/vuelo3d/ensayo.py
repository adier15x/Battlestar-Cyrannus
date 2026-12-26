"""Genera una unidad temporal del banco con captura PNG y zoom de inspección."""
from pathlib import Path
import sys
base = Path(__file__).resolve().parent.parent
src = (base/'banco.cpp').read_text()
src = src.replace('../auditoria/motor.cpp', str(base.parent/'auditoria/motor.cpp'))
src = src.replace('engine.zoom.base = 1.;', 'engine.zoom.base = std::stod(std::getenv("ESCALA"));', 1)
src = src.replace('Frame(engine,', 'Foto(engine,')
src = src.replace('namespace {', '''#include <png.h>
namespace {
void Foto(Engine &engine, const std::string &name)
{
    if(name.rfind("mina",0)!=0 && (name.find("Aesir")!=std::string::npos
        || name.find("Vanir")!=std::string::npos || (name.find("-0-")==std::string::npos
        && name.find("-45-")==std::string::npos)))
        return;
    glClearColor(.036,.095,.18,1);
    glClear(GL_COLOR_BUFFER_BIT);
    engine.draw[engine.currentCalcBuffer].Draw();
    engine.batchDraw[engine.currentCalcBuffer].Draw();
    const bool zoom = engine.zoom.base>1.5;
    const int w=zoom ? 640:360, h=zoom ? 570:294;
    std::vector<unsigned char> buf(3*w*h);
    glPixelStorei(GL_PACK_ALIGNMENT,1);
    glReadPixels((GameWindow::DrawWidth()-w)/2,(GameWindow::DrawHeight()-h)/2,w,h,GL_RGB,GL_UNSIGNED_BYTE,buf.data());
    png_image out{};
    out.version=PNG_IMAGE_VERSION;
    out.width=w;
    out.height=h;
    out.format=PNG_FORMAT_RGB;
    out.flags=0;
    Require(png_image_write_to_file(&out,(frames/(name+".png")).c_str(),0,buf.data(),-3*w,nullptr),"PNG");
}
''',1)
src = src.replace('Tienda(*system, serie);','if(std::getenv("TIENDA")) Tienda(*system, serie);')
src = src.replace('if(!serie.minera.empty())','if(!serie.minera.empty() && std::stod(std::getenv("ESCALA"))==1.)')
Path(sys.argv[1]).write_text(src)
