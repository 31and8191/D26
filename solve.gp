\\ D26 complete finite reduction. GP/PARI 2.11.4.
\\ All Thue calls use thueinit(f,1); no bounded-search option or supplied norm solutions.
default(parisizemax,512000000);
default(realprecision,80);

heval(P,m,n,d) = sum(j=0,d,polcoef(P,j)*m^j*n^(d-j));
allpoints=List();
totalcalls=0;
totalraw=0;
startms=getwalltime();
print("VERSION ",version());
print("THUEINIT_FLAG 1");

for(k=1,3,{
  my(g,M,S,Ds,V,F,c,f,R,RI,G,v1,v2,T,qs,calls=0,raw=0,kept=List());
  if(k==1,
    g=60; M=[35,0,0;0,9,0;0,0,-60];
    S=[180,360,177;-300,-720,-425;-180,-390,-213]; Ds=[20],
    if(k==2,
      g=15; M=[15,-20,0;-20,5,0;0,0,-15];
      S=[-3,0,1;0,6,8;3,8,1]; Ds=[5,20],
      g=-15; M=[15,-20,0;-20,5,0;0,0,15];
      S=[-7,18,-12;-53,138,-90;-2,-2,6]; Ds=[-5,-20]
    )
  );
  V=S*[x^2,x,1]~;
  if(V~*M*V!=0 || matdet(S)==0,error("Conic certificate failed"));
  F=5*V[1]^2-V[2]^2;
  c=sign(pollead(F))*content(F);
  f=F/c;
  if(!polisirreducible(f),error("Quartic unexpectedly reducible"));
  R=matrix(4,4,r,j,polcoef(if(j%2,x,1)*if(j<=2,V[1],V[2]),4-r));
  if(matdet(R)==0,error("Zero resultant"));
  RI=R^-1;
  G=lcm(vector(8,i,denominator(if(i<=4,RI[i,1],RI[i-4,4]))));
  v1=G*RI[,1]; v2=G*RI[,4];
  if(denominator(v1)!=1 || denominator(v2)!=1,error("Nonintegral gcd certificate"));
  print("CASE ",k," M=",M," S=",S," detS=",matdet(S));
  print("CONIC_CERTIFICATE ",S~*M*S);
  print("A=",V[1]," B=",V[2]," C=",V[3]);
  print("F=",F," signed_content=",c," f=",f," irreducible=1");
  print("G=",G," bezout_m3=",v1," bezout_n3=",v2," Ds=",Ds);
  T=thueinit(f,1);
  print("THUEINIT_COMPLETE case=",k," wall_ms=",getwalltime()-startms);
  qs=divisors(G);
  for(j=1,#Ds,for(i=1,#qs,
    my(D=Ds[j],q=qs[i],rhs=D*q^2/c,sols);
    if(denominator(rhs)!=1,next);
    sols=thue(T,rhs);
    calls++; totalcalls++; raw+=#sols; totalraw+=#sols;
    print("THUE case=",k," D=",D," q=",q," rhs=",rhs," solutions=",sols);
    for(h=1,#sols,
      my(m=sols[h][1],n=sols[h][2],aa,bb,zz,yy,tt,t);
      if(heval(f,m,n,4)!=rhs,error("Returned pair fails Thue equation"));
      if(gcd(m,n)!=1,next);
      aa=heval(V[1],m,n,2)/q;
      bb=heval(V[2],m,n,2)/q;
      if(denominator(aa)!=1 || denominator(bb)!=1,next);
      if(gcd(aa,bb)!=1,next);
      if(5*aa^2-bb^2!=D,error("D mismatch"));
      if(k==1,
        zz=2*(5*aa^2+bb^2)/D; yy=-4*aa*bb/D,
        zz=(5*aa^2-10*aa*bb+bb^2)/D; yy=(-5*aa^2+2*aa*bb-bb^2)/D
      );
      if(denominator(zz)!=1 || denominator(yy)!=1 || zz<=0,next);
      if(zz^2-5*yy^2!=if(k==1,4,-4),error("Pell identity failed"));
      tt=(4*zz-1)/3;
      if(denominator(tt)!=1 || tt<=0,next);
      if(!issquare(tt,&t),next);
      if(t%2!=1,next);
      listput(kept,[zz,abs(yy),t]);
      listput(allpoints,[zz,abs(yy),t]);
      print("KEEP case=",k," D=",D," q=",q," m=",m," n=",n," a=",aa," b=",bb," point=",[zz,yy,t]);
    );
  ));
  print("CASE_COMPLETE ",k," calls=",calls," raw_pairs=",raw," points=",Set(kept));
});

allpoints=Set(allpoints);
print("ALL_POINTS ",allpoints);
for(j=1,#allpoints,{
  my(z=allpoints[j][1],t=allpoints[j][3],ln=1,lnnext=3,n=1,tmp);
  while(ln<z,tmp=ln+lnnext;ln=lnnext;lnnext=tmp;n++);
  if(ln!=z,error("A filtered point is not a Lucas number"));
  if(3*((t-1)/2)^2+3*((t-1)/2)+1!=ln,error("Original equation failed"));
  if(fibonacci(n)!=allpoints[j][2],error("Fibonacci coordinate failed"));
  print("ORIGINAL_SOLUTION ",[n,(t-1)/2]," L=",ln," F=",fibonacci(n));
});
print("COMPLETE total_calls=",totalcalls," total_raw_pairs=",totalraw," wall_ms=",getwalltime()-startms);
quit;
