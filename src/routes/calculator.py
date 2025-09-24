from flask import Blueprint, request, jsonify
import math

calculator_bp = Blueprint('calculator', __name__)

@calculator_bp.route('/calculate-enlargement', methods=['POST'])
def calculate_enlargement():
    """
    Calcula o percentual de alargamento ou o diâmetro final necessário
    conforme NBR 16261:2014
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
        
        mode = data.get('mode')  # 'percentage' ou 'diameter'
        
        if mode == 'percentage':
            # Modo 1: Calcular percentual de alargamento
            initial_diameter = data.get('initial_diameter')
            final_diameter = data.get('final_diameter')
            
            if not initial_diameter or not final_diameter:
                return jsonify({'error': 'Diâmetros inicial e final são obrigatórios'}), 400
            
            if initial_diameter <= 0 or final_diameter <= 0:
                return jsonify({'error': 'Diâmetros devem ser valores positivos'}), 400
            
            if final_diameter <= initial_diameter:
                return jsonify({'error': 'Diâmetro final deve ser maior que o inicial'}), 400
            
            # Cálculo do percentual de alargamento
            enlargement_percentage = ((final_diameter - initial_diameter) / initial_diameter) * 100
            
            return jsonify({
                'mode': 'percentage',
                'initial_diameter': initial_diameter,
                'final_diameter': final_diameter,
                'enlargement_percentage': round(enlargement_percentage, 2),
                'calculation': f'({final_diameter} - {initial_diameter}) / {initial_diameter} × 100 = {round(enlargement_percentage, 2)}%'
            })
        
        elif mode == 'diameter':
            # Modo 2: Calcular diâmetro final necessário
            initial_diameter = data.get('initial_diameter')
            target_percentage = data.get('target_percentage')
            
            if not initial_diameter or target_percentage is None:
                return jsonify({'error': 'Diâmetro inicial e percentual desejado são obrigatórios'}), 400
            
            if initial_diameter <= 0:
                return jsonify({'error': 'Diâmetro inicial deve ser um valor positivo'}), 400
            
            if target_percentage <= 0:
                return jsonify({'error': 'Percentual de alargamento deve ser positivo'}), 400
            
            # Cálculo do diâmetro final necessário
            final_diameter = initial_diameter * (1 + target_percentage / 100)
            
            return jsonify({
                'mode': 'diameter',
                'initial_diameter': initial_diameter,
                'target_percentage': target_percentage,
                'final_diameter': round(final_diameter, 3),
                'calculation': f'{initial_diameter} × (1 + {target_percentage}/100) = {round(final_diameter, 3)} mm'
            })
        
        else:
            return jsonify({'error': 'Modo inválido. Use "percentage" ou "diameter"'}), 400
    
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@calculator_bp.route('/evaluate-test', methods=['POST'])
def evaluate_test():
    """
    Avalia se o ensaio de alargamento passou ou falhou
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados não fornecidos'}), 400
        
        enlargement_percentage = data.get('enlargement_percentage')
        has_cracks = data.get('has_cracks', False)  # Default: sem fissuras
        required_percentage = data.get('required_percentage')  # Critério de aceitação
        
        if enlargement_percentage is None:
            return jsonify({'error': 'Percentual de alargamento é obrigatório'}), 400
        
        # Avaliação básica
        evaluation = {
            'enlargement_percentage': enlargement_percentage,
            'has_cracks': has_cracks,
            'required_percentage': required_percentage
        }
        
        # Verificar se atende ao percentual mínimo (se especificado)
        meets_percentage = True
        if required_percentage is not None:
            meets_percentage = enlargement_percentage >= required_percentage
        
        # Resultado final
        passed = meets_percentage and not has_cracks
        
        evaluation.update({
            'meets_percentage_requirement': meets_percentage,
            'no_cracks': not has_cracks,
            'test_result': 'APROVADO' if passed else 'REPROVADO',
            'passed': passed
        })
        
        # Mensagens explicativas
        messages = []
        if not meets_percentage and required_percentage is not None:
            messages.append(f'Alargamento insuficiente: {enlargement_percentage}% < {required_percentage}%')
        if has_cracks:
            messages.append('Presença de fissuras ou defeitos detectada')
        if passed:
            messages.append('Ensaio aprovado conforme NBR 16261:2014')
        
        evaluation['messages'] = messages
        
        return jsonify(evaluation)
    
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@calculator_bp.route('/test-info', methods=['GET'])
def test_info():
    """
    Retorna informações sobre a NBR 16261:2014
    """
    return jsonify({
        'standard': 'ABNT NBR 16261:2014',
        'title': 'Tubos de aço de seção circular — Ensaio de alargamento',
        'description': 'Especifica um método para determinação da capacidade dos tubos de aço de seção circular de suportar uma deformação plástica por alargamento.',
        'formula': 'Alargamento (%) = ((Df - Di) / Di) × 100',
        'where': {
            'Df': 'Diâmetro final (após o alargamento)',
            'Di': 'Diâmetro inicial do tubo'
        },
        'test_conditions': [
            'Temperatura ambiente ou controlada (23°C ± 5°C)',
            'Uso de mandril cônico',
            'Inspeção visual para detectar fissuras ou defeitos'
        ]
    })

