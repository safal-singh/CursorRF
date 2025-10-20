from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

class ReceptiveFieldCalculator:
    def __init__(self):
        self.layers = []
        self.current_rf = 1
        self.current_stride = 1
        
    def add_conv_layer(self, kernel_size, stride=1, padding=0):
        """Add a convolutional layer and update receptive field"""
        # RF formula: new_rf = (current_rf - 1) * stride + kernel_size
        new_rf = (self.current_rf - 1) * self.current_stride + kernel_size
        self.current_rf = new_rf
        self.current_stride *= stride
        
        layer_info = {
            'type': 'Conv2D',
            'kernel_size': kernel_size,
            'stride': stride,
            'padding': padding,
            'rf': self.current_rf,
            'stride_product': self.current_stride
        }
        self.layers.append(layer_info)
        return layer_info
    
    def add_maxpool_layer(self, pool_size, stride=None):
        """Add a max pooling layer and update receptive field"""
        if stride is None:
            stride = pool_size
            
        # For max pooling, RF grows by (pool_size - 1) * current_stride
        new_rf = self.current_rf + (pool_size - 1) * self.current_stride
        self.current_rf = new_rf
        self.current_stride *= stride
        
        layer_info = {
            'type': 'MaxPool2D',
            'pool_size': pool_size,
            'stride': stride,
            'rf': self.current_rf,
            'stride_product': self.current_stride
        }
        self.layers.append(layer_info)
        return layer_info
    
    def reset(self):
        """Reset the calculator"""
        self.layers = []
        self.current_rf = 1
        self.current_stride = 1

# Global calculator instance
calculator = ReceptiveFieldCalculator()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/add_layer', methods=['POST'])
def add_layer():
    data = request.get_json()
    layer_type = data.get('type')
    
    if layer_type == 'conv':
        kernel_size = int(data.get('kernel_size', 3))
        stride = int(data.get('stride', 1))
        padding = int(data.get('padding', 0))
        layer_info = calculator.add_conv_layer(kernel_size, stride, padding)
    elif layer_type == 'maxpool':
        pool_size = int(data.get('pool_size', 2))
        stride = int(data.get('stride', pool_size))
        layer_info = calculator.add_maxpool_layer(pool_size, stride)
    else:
        return jsonify({'error': 'Invalid layer type'}), 400
    
    return jsonify({
        'layer': layer_info,
        'all_layers': calculator.layers,
        'current_rf': calculator.current_rf
    })

@app.route('/reset', methods=['POST'])
def reset():
    calculator.reset()
    return jsonify({'message': 'Calculator reset'})

@app.route('/get_layers', methods=['GET'])
def get_layers():
    return jsonify({
        'layers': calculator.layers,
        'current_rf': calculator.current_rf
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)