function scanMedicine(){

let file = document.getElementById("imageInput").files[0];

if(file){
document.getElementById("result").innerText =
"Medicine image selected: " + file.name;
}

else{
document.getElementById("result").innerText =
"Please upload a medicine image";
}

}