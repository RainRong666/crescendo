var y:number=1;

function add_one(x:number){
    y=y+x;
    return y;
}

for(let i=0;i<4;i++){
    console.log(add_one(1));
}

const x1:number = 1;
function add(x:number):number{
    x++;
    return x;
}
for(let i=0;i<10;i++){
    console.log(add(x1));
}
console.log(x1);