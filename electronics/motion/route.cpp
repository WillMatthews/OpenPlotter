#include <string>
const int W=900,H=700;
constexpr bool reuse_drills=true;
bool plane_at(const std::string& net,int,int y) {
    return net=="GND" || y>=270;
}
bool is_supply(const std::string& net) {
    return net=="V3V3" || net=="GND";
}
int priority(const std::string& net,int cost) {
    return net=="ENN" || net.find("_STEP")!=std::string::npos ? 1 : cost;
}
#include "../tools/paths.hpp"
static void keepouts() {
    rect(40,69.8,48,1.6,-1,true);
    for (int x:{4,86}) for(int y:{4,66}) rect(x,y,6.9,6.9,-1,true);
}
