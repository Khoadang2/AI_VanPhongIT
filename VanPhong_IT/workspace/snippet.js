const reqInput = $('req');
reqInput.onpaste = (e) => {
    const items = e.clipboardData.items;
    for (let i = 0; i < items.length; i++) {
        if (items[i].type.indexOf('image') !== -1) {
            const blob = items[i].getAsFile();
            const file = new File([blob], 'pasted_image_' + Date.now() + '.png', { type: 'image/png' });
            picked.push(file);
            $('up').textContent = '📎 ' + picked.length;
            e.preventDefault();
            break;
        }
    }
};