const products = Array.from({ length: 3 }, () => ({
    name: "T-shirt",
    price : 15,
    inStock: true
}));
console.log(products[0]);
products[1].price=150;
console.log(products);
products.push({name: "Jeans", price: 50, inStock: false});
console.log(products);
products.pop();
console.log(products);
products.forEach(product => {
    console.log(product.name);
});
const productPrices = products.map(product => product.price);
console.log(productPrices);
const inStockProducts = products.filter(product => product.inStock);
console.log(inStockProducts);
for(let i in products[0]){
    console.log(i);
}