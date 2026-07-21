var y:number=1;

function add_one(x:number){
    y=y+x;
    return y;
}

for(let i=0;i<4;i++){
    console.log(add_one(1));
}