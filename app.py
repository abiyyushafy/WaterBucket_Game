from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

GOAL = 4
steps = 0

# State air di setiap ember
water = {'8': 0, '5': 0, '3': 0}

def closest_bucket():
    # Ember yang paling dekat dengan target 4L
    return min(water.keys(), key=lambda k: abs(GOAL - water[k]))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/state')
def state():
    return jsonify({
        'buckets': water,
        'steps': steps,
        'target_bucket': closest_bucket(),
        'win': GOAL in water.values()
    })

@app.route('/reset', methods=['POST'])
def reset():
    global steps, water
    water = {'8': 0, '5': 0, '3': 0}
    steps = 0
    return jsonify({'message': 'Game direset'})

@app.route('/hint')
def hint():
    if GOAL in water.values():
        return jsonify({'error': 'Game sudah selesai'}), 409

    return jsonify({
        'hint': 'Gunakan Fill untuk mengambil air dari sumber, lalu Pour antar ember'
    })

@app.route('/move', methods=['POST'])
def move():
    global steps

    try:
        data = request.json
        if not data:
            raise KeyError('JSON kosong')

        action = data.get('action')
        src = data.get('src')
        dst = data.get('dst')

        if GOAL in water.values():
            raise RuntimeError('Game sudah selesai')

        if action not in ('F', 'E', 'P'):
            raise ValueError('Aksi tidak valid')

        if src not in water:
            raise ValueError('Bucket sumber tidak valid')

        # ======================
        # FILL → AMBIL AIR DARI SUMBER
        # ======================
        if action == 'F':
            capacity = int(src)
            if water[src] == capacity:
                raise ValueError('Bucket sudah penuh')

            water[src] = capacity

        # ======================
        # EMPTY → BUANG AIR
        # ======================
        elif action == 'E':
            if water[src] == 0:
                raise ValueError('Bucket sudah kosong')

            water[src] = 0

        # ======================
        # POUR → PINDAH ANTAR BUCKET
        # ======================
        elif action == 'P':
            if dst not in water:
                raise ValueError('Bucket tujuan tidak valid')

            if src == dst:
                raise ValueError('Bucket sumber dan tujuan sama')

            if water[src] == 0:
                raise ValueError('Bucket sumber kosong')

            dst_capacity = int(dst)
            space = dst_capacity - water[dst]

            if space == 0:
                raise ValueError('Bucket tujuan sudah penuh')

            poured = min(space, water[src])
            water[src] -= poured
            water[dst] += poured

        steps += 1

        return jsonify({
            'buckets': water,
            'steps': steps,
            'target_bucket': closest_bucket(),
            'win': GOAL in water.values()
        })

    except KeyError as e:
        return jsonify({'error': f'Data tidak lengkap: {e}'}), 400
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except RuntimeError as e:
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        return jsonify({'error': f'Error tak terduga: {e}'}), 500

if __name__ == '__main__':
    app.run(debug=True)
