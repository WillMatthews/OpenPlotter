// Build: c++ -O3 -std=c++17 route.cpp -o route
#include <string>
const int W=1160,H=850;
constexpr bool reuse_drills=false;
bool plane_at(const std::string& net,int x,int) {
    return net=="GND" || (net=="V3V3" ? x<724 : x>739);
}
bool is_supply(const std::string& net) {
    return net=="ACT_5V1"||net=="V3V3"||net=="GND";
}
int priority(const std::string& net,int cost) {
    if(net=="SPARE16"||net=="SPARE17")return 20000;
    return (net=="STOCK" || net=="WING_R") ? 1 : cost;
}
#include "../tools/paths.hpp"
static void keepouts() {
    rect(60,34.5,14.8,17,-1,true);
    for(int x:{5,111})for(int y:{5,80})rect(x,y,7.2,7.2,-1,true);
}
