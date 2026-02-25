#include<iostream>
using namespace std;
bool quen_chess(int x1,int y1,int x2,int y2){
   if(x1==x2 || y1==y2){
       return true;
    }if((x1+y1 == x2+y2) || (x1-y1==x2-y2) ){
        return true;
    } 
    return false;
}
bool king_chess(int x1,int y1,int x2,int y2){
    if(x1==x2 && y1==y2){
        return true;
    }else if (quen_chess(x1,x2,u1,v1)||quen_chess(x1,x2,u2,v2)){
        return false;
    }
     return king_chess(x1+1,y1,x2,y2) || king_chess(x1-1,y1,x2,y2) || king_chess(x1,y1+1,x2,y2) || king_chess(x1,y1-1,x2,y2) || king_chess(x1+1,y1+1,x2,y2) || king_chess(x1-1,y1-1,x2,y2) || king_chess(x1+1,y1-1,x2,y2) || king_chess(x1-1,y1+1,x2,y2);
}
int main() {
   // int n;
   // int q_x1,q_y1,q_x2,q_y2;
   // int k_x1,k_y1,k_x2,k_y2;
   // cin>>n;
   // cin>>k_x1>>k_y1>>k_x2>>k_y2;
   // cin>>q_x1>>q_y1>>q_x2>>q_y2;
   cout<<queen_chess(4,4,5,5)<<endl;
    return 0;
}