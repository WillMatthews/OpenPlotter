// Two copper layers. Reserve the antenna end, fastener keepouts and USB edge.
#include <string>
const int W=900,H=700;
constexpr bool reuse_drills=true;
bool plane_at(const std::string&,int,int){return false;}
bool is_supply(const std::string& net){return net=="GND";}
int priority(const std::string& n,int cost) {
    return n.find("_STEP")!=std::string::npos ? 5 : cost;
}
#include "../../../electronics/tools/paths.hpp"
static void keepouts() {
    rect(18,11.7,37,23.4,-1,true);
    for(int x:{4,86}) for(int y:{4,66}) rect(x,y,7,7,-1,true);
}
