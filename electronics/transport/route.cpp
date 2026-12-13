// Small board-specific two-sided signal router. Inner layers carry planes.
// Build: c++ -O3 -std=c++17 route.cpp -o route
#include <algorithm>
#include <cmath>
#include <iostream>
#include <queue>
#include <map>
#include <vector>
#include <string>
using namespace std;
const int W=1160,H=850,N=W*H, INF=100000000;
int block[3*N], dist_[2*N],prev_[2*N];
int dx[]={1,1,0,-1,-1,-1,0,1},dy[]={0,1,1,1,0,-1,-1,-1};
map<string,int> ids;
int id(string net) {
    if (!ids.count(net)) {int n=ids.size()+1; ids[net]=n;}
    return ids[net];
}
int x(int p){return p%W;}
int y(int p){return (p%N)/W;}
int plane(int p){return p/N;}
int point(double a,double b){return int(round(b*10))*W+int(round(a*10));}
void mark(int p,int owner){if (!block[p])block[p]=owner;else if (block[p]!=owner)block[p]=-1;}
void rect(double a,double b,double w,double h,int n,bool tht) {
    for (int j=max(0,int(10*(b-h*.5-1)));j<min(H,int(10*(b+h*.5+1)));j++)
    for (int i=max(0,int(10*(a-w*.5-1)));i<min(W,int(10*(a+w*.5+1)));i++) {
        double gap=hypot(max(0.,abs(i*.1-a)-w*.5),max(0.,abs(j*.1-b)-h*.5));
        int p=j*W+i;
        if(gap<.303){mark(p,n);if(tht)mark(p+N,n);}
        if(gap<.51)mark(p+2*N,-1);
    }
}
void stroke(double a,double b,double c,double d,double width,int z,int n) {
    int count=max(1,int(ceil(hypot(c-a,d-b)*10)));
    for(int k=0;k<=count;k++){
        double cx=a+(c-a)*k/count,cy=b+(d-b)*k/count;
        double r=width*.5;
        for(int j=max(0,int(10*(cy-r-1)));j<min(H,int(10*(cy+r+1)));j++)
        for(int i=max(0,int(10*(cx-r-1)));i<min(W,int(10*(cx+r+1)));i++){
            double gap=hypot(i*.1-cx,j*.1-cy)-r;
            if (gap<.307)mark(j*W+i+z*N,n);
            if (gap<.507)mark(j*W+i+2*N,n);
        }
    }
}
void via(double a,double b,int n) {
    for (int z=0;z<2;z++)stroke(a,b,a,b,.6,z,n);
    rect(a,b,.5,.5,n,true);
}
struct End{int p;bool tht;};
struct Job{string name;End src,tgt;int cost;};
int octile(int p,int q){
    int a=abs(x(p)-x(q)),b=abs(y(p)-y(q));return max(a,b)*10+4*min(a,b);
}
vector<int> touched;
using Item=pair<int,int>;
bool route(Job job) {
    priority_queue<Item,vector<Item>,greater<Item>> q;
    bool supply=job.tgt.p<0;
    int n=id(job.name),goal=job.tgt.p,end=-1;
    for(int i:touched)dist_[i]=INF;
    touched.clear();
    auto add=[&](int p,int cost,int last){
        if(cost>=dist_[p]||(block[p]&&block[p]!=n))return;
        dist_[p]=cost;prev_[p]=last;touched.push_back(p);
        q.push({cost+(supply?0:octile(p,goal)),p});
    };
    add(job.src.p,0,-1);
    if(job.src.tht)add(job.src.p+N,0,-1);
    while(!q.empty()){
        auto [f,p]=q.top();q.pop();
        int cost=dist_[p];
        if(f!=cost+(supply?0:octile(p,goal)))continue;
        bool available=block[(p%N)+2*N]==0;
        if(supply){
            if(available && (job.name=="GND"||(job.name=="V3V3"? x(p)<724:x(p)>739))){end=p;break;}
            if(cost>800)break;
        } else if (p==goal || (job.tgt.tht && p==goal+N)){end=p;break;}
        for(int i=0;i<8;i++){
            int v=p+dy[i]*W+dx[i];
            if(x(v)<7||x(v)>W-7||y(v)<7||y(v)>H-7)continue;
            int bend=prev_[p]<0||p-prev_[p]==v-p?0:15;
            add(v,cost+10+(i%2)*4+bend,p);
        }
        if(available && !supply)add(p%N+(1-plane(p))*N,cost+430,p);
    }
    if(end<0){cerr<<"blocked "<<job.name<<" ("<<x(job.src.p)<<","<<y(job.src.p)<<")\n";return false;}
    auto drill=[&](int p){
        via(x(p)*.1,y(p)*.1,n);
        cout<<"via "<<job.name<<" "<<x(p)*.1<<" "<<y(p)*.1<<"\n";
    };
    if(supply)drill(end);
    while(prev_[end]>=0){
        int a=end,b=prev_[a],delta=b-a;
        if(abs(delta)==N){drill(a);end=b;continue;}
        while(prev_[b]>=0 && prev_[b]-b==delta)b=prev_[b];
        stroke(x(a)*.1,y(a)*.1,x(b)*.1,y(b)*.1,.2,plane(a),n);
        cout<<"seg "<<job.name<<" "<<x(a)*.1<<" "<<y(a)*.1<<" "<<x(b)*.1<<" "<<y(b)*.1<<" "<<plane(a)<<"\n";
        end=b;
    }
    return true;
}
int main(){
    fill(dist_,dist_+2*N,INF);
    map<string,vector<End>> nodes;
    vector<Job> jobs;
    string kind,name,pin;
    rect(60,34.5,14.8,17,-1,true);
    for(int x:{5,111})for(int y:{5,80})rect(x,y,7.2,7.2,-1,true);
    while(cin>>kind>>name){
        double a,b,c,d,w;int z;int n=id(name);
        if (kind=="pad"){
            int keep;cin>>pin>>a>>b>>c>>d>>z>>keep;
            rect(a,b,c,d,n,z);
            if(!keep)continue;
            if(name=="ACT_5V1"||name=="V3V3"||name=="GND"){
                if(!z)jobs.push_back({name,{point(a,b),false},{-1,true},0});
            } else nodes[name].push_back({point(a,b),bool(z)});
        } else if(kind=="seg"){
            cin>>a>>b>>c>>d>>w>>z;stroke(a,b,c,d,w,z,n);
        } else {cin>>a>>b;via(a,b,n);}
    }
    for(auto &row:nodes){
        vector<End> rem=row.second,tree={rem.back()};
        rem.pop_back();
        while(!rem.empty()){
            int best=INF,i0=-1,j0=-1;
            for(int i=0;i<int(tree.size());i++)for(int j=0;j<int(rem.size());j++){
                int cost=octile(tree[i].p,rem[j].p);
                if(cost<best){best=cost;i0=i;j0=j;}
            }
            jobs.push_back({row.first,tree[i0],rem[j0],(row.first=="STOCK" || row.first=="WING_R") ? 1 : best});
            tree.push_back(rem[j0]);rem.erase(rem.begin()+j0);
        }
    }
    stable_sort(jobs.begin(),jobs.end(),[](auto l,auto r){return l.cost<r.cost;});
    int failed=0;
    for(auto job:jobs)failed+=!route(job);
    cerr<<failed<<" failed of "<<jobs.size()<<" paths\n";
    return failed?1:0;
}
