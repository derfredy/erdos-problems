/* verify672.c — INDEPENDENT checker for the Erdos #672 bounded search.
 *
 * Independence from sieve672.c (the engine):
 *   - Smooth set: generated recursively over prime exponent vectors,
 *     NOT via a smallest-prime-factor table scan.
 *   - S_l construction: nested products a*b^l over the generated smooth
 *     list (engine uses its own construction).
 *   - Term membership: trial division by small primes, NOT a byte table.
 *   - Survivor test: full prime factorization of every term, exponent
 *     sums per prime over the whole product, gcd of those sums; solution
 *     at exponent l iff l divides the gcd. (Engine: accumulated small-prime
 *     valuations + residual prime logic.)
 *   - Single-threaded, deterministic ordering.
 *
 * Shared by necessity (the mathematics, cross-validated lemma-free by
 * naive672.py at small X): the primitive-AP lemma
 *   gcd(n+id, n+jd) | (i-j)  =>  any prime p > k-1 divides at most one
 *   term  =>  product an l-th power => every term = a*(b^l), a (k-1)-smooth.
 *
 * Usage: verify672 X k lmin [lmax]
 * Final line: VERIFYDONE X=<X> K=<k> found=<n> */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint64_t X; static int K, LMIN, LMAX, THRESH, M;

static int is_prime_l(int v){ if(v<2) return 0; for(int p=2;(long)p*p<=v;p++) if(v%p==0) return 0; return 1; }

static int plist[200000]; static int npl;
static void sieve_primes(int limit){
    char *c = calloc(limit+1,1);
    for(int p=2;p<=limit;p++){ if(!c[p]){ plist[npl++]=p; if((long)p*p<=limit) for(long q=(long)p*p;q<=limit;q+=p) c[q]=1; } }
    free(c);
}

/* THRESH-smooth numbers <= X via DFS over exponent vectors */
static uint64_t *sm; static size_t nsm, csm; static int npl_small;
static void gen(int idx, uint64_t val){
    if (nsm==csm){ csm=csm?csm*2:4096; sm=realloc(sm,csm*sizeof(uint64_t)); }
    if (idx==npl_small){ sm[nsm++]=val; return; }
    uint64_t v=val;
    while (v<=X){ gen(idx+1, v); if (v > X/(uint64_t)plist[idx]) break; v*=plist[idx]; }
}
static int cmpu(const void*a,const void*b){ uint64_t x=*(const uint64_t*)a,y=*(const uint64_t*)b; return x<y?-1:(x>y?1:0); }

static uint64_t smallp[64]; static int nsp;
static int smooth_member(uint64_t t){
    for(int i=0;i<nsp;i++){ uint64_t p=smallp[i]; while(t%p==0) t/=p; if(t==1) return 1; }
    return t==1;
}

/* full-factorization survivor test: l divides gcd of product exponents? */
static uint64_t gp[1024]; static int gg[1024]; static int ngp;
static void add_prime_exp(uint64_t p,int e){
    for(int i=0;i<ngp;i++) if(gp[i]==p){ gg[i]+=e; return; }
    if(ngp>=1024){ fprintf(stderr,"factor overflow\n"); exit(2); }
    gp[ngp]=p; gg[ngp]=e; ngp++;
}
static int igcd(int a,int b){ while(b){int t=a%b;a=b;b=t;} return a; }
static int product_is_lth_power(uint64_t n, uint64_t d, int l){
    ngp=0;
    for(int t=0;t<K;t++){
        uint64_t v=n+(uint64_t)t*d;
        for(int pi=0;pi<npl;pi++){
            uint64_t p=plist[pi]; if(p*p>v) break;
            int e=0; while(v%p==0){ v/=p; e++; }
            if(e) add_prime_exp(p,e);
        }
        if(v>1) add_prime_exp(v,1);
    }
    int g=0; for(int i=0;i<ngp;i++) g=igcd(g,gg[i]);
    return g>1 && g%l==0;
}

static uint64_t ugcd(uint64_t a,uint64_t b){ while(b){uint64_t t=a%b;a=b;b=t;} return a; }

static int cmpu64(const void*a,const void*b){ uint64_t x=*(const uint64_t*)a,y=*(const uint64_t*)b; return x<y?-1:(x>y?1:0); }
static void enumerate(uint64_t *S, size_t ns, int l, uint64_t *found, int merged){
    uint64_t walks=0;
    for(size_t i=0;i<ns;i++){
        uint64_t v0=S[i];
        for(size_t j=i+1;j<ns;j++){
            uint64_t diff=S[j]-v0;
            if(diff%(uint64_t)M) continue;
            uint64_t d=diff/(uint64_t)M;
            if(v0+(uint64_t)M*d>X) break;
            if(ugcd(v0,d)!=1) continue;
            walks++;
            int ok=1;
            for(int t=1;t<K-1;t++){
                uint64_t term=v0+(uint64_t)t*d;
                if(merged){ if(!smooth_member(term)){ ok=0; break; } }
                else { if(!bsearch(&term,S,ns,sizeof(uint64_t),cmpu64)){ ok=0; break; } }
            }
            if(!ok) continue;
            if(product_is_lth_power(v0,d,l)){
                (*found)++;
                printf("COUNTEREXAMPLE k=%d l=%d n=%llu d=%llu M=%llu\n",K,l,
                    (unsigned long long)v0,(unsigned long long)d,
                    (unsigned long long)(v0+(uint64_t)M*d)); fflush(stdout);
            }
        }
        if(i%20000==0) fprintf(stderr,"  l=%d i=%zu/%zu walks=%llu\n",l,i,ns,(unsigned long long)walks);
    }
}

int main(int argc,char**argv){
    if(argc<4){ fprintf(stderr,"usage: verify672 X k lmin [lmax]\n"); return 1; }
    X=strtoull(argv[1],0,10); K=atoi(argv[2]); LMIN=atoi(argv[3]);
    LMAX=argc>4?atoi(argv[4]):K*(64-__builtin_clzll(X)); if(LMAX>2000)LMAX=2000;
    THRESH=K-1; M=K-1;
    sieve_primes(200000); /* sqrt cap: supports X <= 4e10 */
    for(int i=0;i<npl && plist[i]<=THRESH;i++) smallp[nsp++]=plist[i];
    npl_small=nsp;
    gen(0,1);
    qsort(sm,nsm,sizeof(uint64_t),cmpu);
    fprintf(stderr,"VERIFY X=%llu K=%d lmin=%d lmax=%d smooth=%zu\n",(unsigned long long)X,K,LMIN,LMAX,nsm);
    int pnext=THRESH+1; while(!is_prime_l(pnext)) pnext++;
    uint64_t found=0; int smooth_done=0;
    for(int l=LMIN;l<=LMAX;l++){
        uint64_t pw=1; int merged=0;
        for(int e=0;e<l;e++){ pw*=pnext; if(pw>X){ merged=1; break; } }
        if(merged){
            if(smooth_done) continue;
            smooth_done=1;
            fprintf(stderr,"l=%d merged (S=smooth set, size=%zu)\n",l,nsm);
            enumerate(sm,nsm,l,&found,1);
            continue;
        }
        /* true S_l = { a*b^l <= X : a THRESH-smooth } */
        size_t cap=4096, ns=0; uint64_t *S=malloc(cap*sizeof(uint64_t));
        for(uint64_t b=1;;b++){
            uint64_t bl=1; int ov=0;
            for(int e=0;e<l;e++){ if(bl>X/b){ ov=1; break; } bl*=b; }
            if(ov) break;
            for(size_t a=0;a<nsm;a++){
                uint64_t v=sm[a];
                if(v>X/bl) break; /* sm sorted */
                v*=bl;
                if(ns==cap){ cap*=2; S=realloc(S,cap*sizeof(uint64_t)); }
                S[ns++]=v;
            }
        }
        qsort(S,ns,sizeof(uint64_t),cmpu);
        size_t u=0; for(size_t i=0;i<ns;i++) if(!u||S[i]!=S[u-1]) S[u++]=S[i];
        fprintf(stderr,"l=%d |S_l|=%zu\n",l,u);
        if(u>3000000){ fprintf(stderr,"S_l too large for checker at l=%d\n",l); free(S); return 3; }
        enumerate(S,u,l,&found,0);
        free(S);
    }
    fprintf(stderr,"VERIFYDONE X=%llu K=%d found=%llu\n",(unsigned long long)X,K,(unsigned long long)found);
    printf("VERIFYDONE X=%llu K=%d found=%llu\n",(unsigned long long)X,K,(unsigned long long)found);
    return 0;
}
