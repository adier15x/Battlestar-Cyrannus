// Genera desde cero los chorros aditivos de Cyrannus. C++17 y libpng 1.6.
#include <algorithm>
#include <array>
#include <cmath>
#include <filesystem>
#include <png.h>
#include <string>
#include <vector>

using Color = std::array<double, 3>;
struct Motor {
    const char *nombre;
    Color borde, plasma, foco;
};

constexpr Motor motores[] = {
    {"colonial", {12, 80, 255}, {14, 187, 255}, {178, 247, 255}},
    {"cylon", {255, 5, 38}, {255, 30, 8}, {255, 150, 83}},
    {"zhakor", {99, 16, 255}, {181, 66, 255}, {209, 209, 255}},
    {"civil", {245, 50, 4}, {255, 149, 29}, {255, 232, 164}},
    {"independiente", {4, 130, 152}, {6, 251, 164}, {166, 255, 231}},
    {"archivo", {47, 18, 247}, {68, 92, 255}, {255, 246, 183}},
};

double gauss(double x)
{
    return std::exp(-x*x);
}

// El centro de la imagen coincide con la boca. Las ondas se desplazan
// hacia popa y la intensidad en el arranque permanece estable.
Color muestra(int tipo, double x, double y, double fase)
{
    const auto &m = motores[tipo];
    const double t = std::max(0., y / (1. + .032*std::sin(fase)));
    const double envolvente = std::pow(std::max(0., 1.-t), 1.35);
    const double onda = std::cos(35.*t - fase);
    const double radio = std::max(.025, (.32 + .094*gauss((t-.15)/.13))*(1.-.83*t));
    const double u = std::abs(x) / radio;
    double corona = .53*gauss(u*.64);
    double haz = .8*gauss(u*1.3);
    double nucleo = gauss(u*2.8)*std::exp(-t*5.);
    switch(tipo)
    {
        case 0: // Tobera tubular con diamantes de choque
            haz += .45*gauss((u-.68)*5.)*std::exp(-t*4.);
            nucleo += .94*gauss(u*3.)*std::pow(.5+.5*onda, 3)*std::exp(-t*1.4);
            break;
        case 1: // Dos filos convergentes y un núcleo fino
            haz = .84*gauss((u-.63-.06*onda)*4.1)+.44*gauss(u*1.8);
            nucleo *= 1.32;
            corona *= 1.2;
            break;
        case 2: // Filamentos trenzados con pulso desplazado
            haz = .75*gauss((x/radio-.65*std::sin(t*15.-fase))*3.6)
                + .75*gauss((x/radio+.65*std::sin(t*15.-fase))*3.6);
            corona *= 1.25;
            nucleo += .32*gauss(4.*u);
            break;
        case 3: // Penacho térmico difuso
            haz *= 1.+.14*std::sin(45.*t+u*3.-2.*fase);
            nucleo = 1.3*gauss(u*1.8)*std::exp(-t*7.);
            break;
        case 4: // Dos canales paralelos
            haz = 1.16*gauss((u-.43)*3.8);
            nucleo = .88*gauss((u-.43)*6.)*std::exp(-t*3.);
            break;
        case 5: // Espina dorada y pulsos concéntricos
            haz *= .6+.55*std::pow(.5+.5*std::cos(52.*t+u*u-fase), 3);
            nucleo = 1.6*gauss(u*4.)*std::exp(-t*1.8);
            break;
    }
    const double labio = gauss(y/.028)*gauss(x/.38);
    const double entrada = y < 0. ? gauss(y/.037) : 1.;
    const double halo = .29*gauss(x/.6)*gauss(y/.124);
    Color luz{};
    for(int c = 0; c < 3; ++c)
        luz[c] = .79*halo*m.borde[c] + .73*labio*m.foco[c] + .83*entrada*envolvente*
            (corona*m.borde[c] + haz*m.plasma[c] + nucleo*m.foco[c]);
    return luz;
}

int main()
{
    const std::filesystem::path carpeta = "images/effect/cyrannus/motores";
    std::filesystem::create_directories(carpeta);
    constexpr int ancho = 96, alto = 512;
    std::vector<unsigned char> pixeles(ancho*alto*4);
    for(unsigned tipo = 0; tipo < std::size(motores); ++tipo)
        for(int fase = 0; fase < 8; ++fase)
        {
            for(int y = 0; y < alto; ++y)
                for(int x = 0; x < ancho; ++x)
                {
                    Color luz = muestra(tipo, (x+.5-ancho/2)/46., (y+.5-alto/2)/244.,
                        fase*std::acos(-1.)/4.);
                    int i = 4*(ancho*y+x);
                    // El lector premultiplica antes de aplicar la mezcla aditiva.
                    int a = std::clamp<int>(std::lround(*std::max_element(luz.begin(), luz.end())), 0, 255);
                    pixeles[i+3] = a;
                    for(int c = 0; c < 3; ++c)
                        pixeles[i+c] = a ? std::min(255L, std::lround(luz[c]*255./a)) : 0;
                }
            png_image png{};
            png.version = PNG_IMAGE_VERSION;
            png.width = ancho;
            png.height = alto;
            png.format = PNG_FORMAT_RGBA;
            auto archivo = carpeta / (motores[tipo].nombre + std::string("+") + std::to_string(fase) + ".png");
            if(!png_image_write_to_file(&png, archivo.string().c_str(), 0, pixeles.data(), 0, nullptr))
                return 1;
        }
}
