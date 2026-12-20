#include <gudhi/Bitmap_cubical_complex_base.h>
#include <gudhi/Bitmap_cubical_complex_periodic_boundary_conditions_base.h>
#include <gudhi/Bitmap_cubical_complex.h>
#include <cassert>
#include <climits>
#include <numeric>
#include <iostream>
struct Probe: Gudhi::cubical_complex::Bitmap_cubical_complex_base<double>{
 using Bitmap_cubical_complex_base<double>::checked_size_product;
};
int main(){
 std::vector<std::size_t> v(5);
 std::iota(v.begin(),v.end(),std::size_t(INT_MAX)-2);
 assert(v[3]==std::size_t(INT_MAX)+1);
 for(std::size_t n: {512,713,731,1080}){
  for(int extra: {0,1}){
   std::size_t count=1;
   for(int i=0;i<3;++i)count=Probe::checked_size_product(count,2*n+extra);
   assert(count==(2*n+extra)*(2*n+extra)*(2*n+extra));
   std::cout<<n<<" "<<extra<<" "<<count<<"\n";
  }
 }
 bool caught=false;
 try{Probe::checked_size_product(std::vector<double>().max_size(),2);}catch(const std::length_error&){caught=true;}
 assert(caught);
 std::cout<<"PATCHED_BOUNDARIES_PASS\n";
}
