const API = "http://127.0.0.1:5000";

let chart;

window.onload = () => {
    loadProperties();
};

// ADD
function addProperty() {
    const data = {
        location: location.value,
        price: +price.value,
        size: +size.value,
        bhk: +bhk.value
    };

    fetch(API+"/add-property", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify(data)
    }).then(()=>loadProperties());
}

// LOAD
function loadProperties(){
    fetch(API+"/properties")
    .then(r=>r.json())
    .then(renderList);
}

// LIST
function renderList(data){
    propertyList.innerHTML="";
    let loc=[], priceArr=[];

    data.forEach(p=>{
        propertyList.innerHTML+=`
        <li>
        ${p.location} - ₹${p.price} - ${p.size} sqft - ${p.bhk} BHK
        <button onclick="deleteProperty(${p.id})">❌</button>
        </li>`;

        loc.push(p.location);
        priceArr.push(p.price);
    });

    renderChart(loc,priceArr);
}

// DELETE
function deleteProperty(id){
    fetch(API+"/delete-property/"+id,{method:"DELETE"})
    .then(()=>loadProperties());
}

// FILTER
function filterProperties(){
    const s=filterLocation.value.toLowerCase();

    fetch(API+"/properties")
    .then(r=>r.json())
    .then(d=>renderList(d.filter(x=>x.location.toLowerCase().includes(s))));
}

// CHART
function renderChart(loc,priceArr){
    if(chart) chart.destroy();
    chart=new Chart(priceChart,{
        type:"bar",
        data:{labels:loc,datasets:[{data:priceArr}]}
    });
}

// ROI
function calculateROI(){
    const p=+roiPrice.value;
    const r=+roiRent.value;

    if(!p || !r){
        roiResult.innerText="Enter valid values";
        return;
    }

    roiResult.innerText=`ROI: ${((r*12/p)*100).toFixed(2)}%`;
}

// ML
function predictPrice(){
    fetch(API+"/predict",{
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
            size:+predictSize.value,
            bhk:+predictBhk.value
        })
    })
    .then(r=>r.json())
    .then(d=>{
        result.innerText = d.error ? d.error : "₹"+d.predicted_price;
    });
}