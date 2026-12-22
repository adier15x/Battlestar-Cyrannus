"""Reúne las pruebas de cañones, salvas, montajes especiales y tracción en un ejecutable."""
from pathlib import Path
import sys
t = Path(__file__).resolve().parents[1]
src = (t/'banco.cpp').read_text().replace('../auditoria/motor.cpp',str(t.parent/'auditoria/motor.cpp'))
especial = (t/'septima/banco.cpp').read_text()
aux = especial[especial.index('void Captura('):especial.index('void TiendaGrupo(')]
aux += especial[especial.index('void Flota('):especial.index('\n}\n\nint main(')]
aux = aux.replace('engine.zoom.base = engine.zoom.modifier = 1.;', 'engine.zoom.base = escala; engine.zoom.modifier = 1.;')
aux = aux.replace('Captura(key+' , 'if(angle==0 || angle==45) Captura(key+').replace(
    '660+std::lround(center().X())-96,400+std::lround(center().Y())-96,192,192',
    '900+std::lround(center().X()*escala)-64,688+std::lround(center().Y()*escala)-64,128,128')
aux = aux.replace('260,0,800,800','500,288,800,800')
assert '192,192' not in aux
src = src.replace('void Vuelo(', 'double escala = 1.;\n'+aux+'\nvoid Vuelo(')
src = src.replace('engine.zoom.base = 1.;', 'engine.zoom.base = escala;',1)
src = src.replace('Frame(engine, label + "-" + phase);', '''if(rumbo == 0 || rumbo == 45)
        {
            glClearColor(.027f,.045f,.07f,1);
            glClear(GL_COLOR_BUFFER_BIT);
            engine.draw[engine.currentCalcBuffer].Draw();
            engine.batchDraw[engine.currentCalcBuffer].Draw();
            Captura(label + "-" + phase,900+std::lround(center.X()*escala)-64,
                688+std::lround(center.Y()*escala)-64,128,128);
        }''')
src = src[:src.index('auto serie = Seleccion();')]+'''
        SDL_SetWindowSize(SDL_GL_GetCurrentWindow(),1800,1376);
        SDL_PumpEvents();
        GameWindow::AdjustViewport();
        GameWindow::Step();
        Require(GameWindow::DrawWidth()==1800 && GameWindow::DrawHeight()==1376,"Resolución");
        std::ifstream input(std::getenv("TORRETAS_TSV"));
        int fallos=0;
        auto root=frames;
        for(std::string row;std::getline(input,row);)
        {
            std::istringstream line(row);
            std::string tipo,id,clave;
            std::getline(line,tipo,'\\t');
            std::getline(line,id,'\\t');
            std::getline(line,clave);
            const auto *arma=GameData::Outfits().Find(id);
            Require(arma && arma->GetWeapon(),"Falta "+id);
            std::vector<std::string> cascos={halberd,glaive};
            if(tipo=="xl") cascos={"Colonial Battlestar","Colonial Minerva"};
            if(arma->Get("bsg heavy ordnance mounts")<0.) cascos={"Colonial Aesir","Colonial Vanir"};
            if(clave=="remos") cascos={"BSG Colonial Ore Miner","BSG Prospecting Skiff"};
            if(clave=="undertow")
            {
                cascos.insert(cascos.end(),{"Undertow Husk","Undertow Maw","Undertow Eclipse"});
                escala=1.;
                frames=root;
                for(int i=2;i<=4;++i) Flota(*system,*arma,cascos[i],2*(i-1));
            }
            if(id.starts_with("Cylon ") || id.starts_with("BC Cylon") || id.starts_with("BC cyl") || tipo=="cylon")
                cascos.push_back(tipo=="xl"?"Cylon Basestar":"Cylon Jormung");
            for(int i=0;i<(int)cascos.size();++i)
                for(int angle:{0,45,90,180,270})
                {
                    escala=angle==0 || angle==45 ? 2.9 : 1.;
                    frames=root;
                    try {
                        if(tipo=="especial")
                            Ensayo(*system,*arma,cascos[i],angle,clave+"-"+std::to_string(i)+"-"+std::to_string(angle));
                        else
                            Vuelo(*system,cascos[i],id,angle);
                        if(i==0 && angle==0)
                        {
                            escala=1.;
                            frames=root/"normal";
                            std::filesystem::create_directories(frames);
                            if(tipo=="especial")
                                Ensayo(*system,*arma,cascos[i],angle,clave+"-0-0");
                            else
                                Vuelo(*system,cascos[i],id,angle);
                        }
                    } catch(const std::exception &e) {
                        ++fallos;
                        std::cerr<<"FALLO,"<<id<<','<<cascos[i]<<','<<angle<<','<<e.what()<<std::endl;
                        break;
                    }
                }
        }
        std::cout<<"FALLOS,"<<fallos<<std::endl;
        Require(!fallos,"Revisar los casos fallidos");
        GameWindow::Quit();
        return 0;
    }
    catch(const std::exception &e) {std::cerr<<e.what()<<std::endl;return 1;}
}
'''
Path(sys.argv[1]).write_text(src)
