let mouseX = 0, mouseY = 0;
let ball1X = 0, ball1Y = 0;
let ball2X = 0, ball2Y = 0;

document.addEventListener('mousemove', (e) => {
    mouseX = e.clientX;
    mouseY = e.clientY;
});

function animate() {
    // La mancha 1 sigue al ratón con suavidad (viscosidad)
    ball1X += (mouseX - ball1X) * 0.05;
    ball1Y += (mouseY - ball1Y) * 0.05;

    // La mancha 2 se mueve un poco más lento o en dirección distinta
    ball2X += (mouseX - ball2X) * 0.03;
    ball2Y += (mouseY - ball2Y) * 0.02;

    document.getElementById('gradient1').style.transform = 
        `translate(${ball1X - 175}px, ${ball1Y - 175}px)`;

    document.getElementById('gradient2').style.transform = 
        `translate(${(window.innerWidth - ball2X) - 175}px, ${(window.innerHeight - ball2Y) - 175}px)`;

    requestAnimationFrame(animate);
}

animate();