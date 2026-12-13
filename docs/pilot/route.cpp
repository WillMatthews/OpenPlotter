// Router for 0.20 mm pilot signals only. All load paths are specified in layout.py.
#include <string>
const int W=920,H=720;
constexpr bool reuse_drills=true;
bool plane_at(const std::string&,int,int){return false;}
bool is_supply(const std::string&){return false;}
int priority(const std::string&,int cost){return cost;}
#include "../../electronics/tools/paths.hpp"
static void keepouts(){
    for(int i:{5,87}) for(int j:{5,67})rect(i,j,7.5,7.5,-1,true);
    // Leave the return underneath the DC terminals continuous.
    for(int j=0;j<96;j++)for(int i=0;i<W;i++)mark(j*W+i+N,-1);
}
