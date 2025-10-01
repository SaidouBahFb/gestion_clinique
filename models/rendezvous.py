# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from datetime import datetime, timedelta
from odoo.exceptions import ValidationError

class RendezVous(models.Model):
    _name = 'clinique.rendezvous'
    _description = "Rendez-vous médical"
    _order = 'date_heure desc'
    _rec_name = 'name'
    # _inherit = ['mail.thread', 'mail.activity.mixin']  # Temporairement désactivé pour simplifier

    # Informations principales
    name = fields.Char(
        string="Référence",
        default=lambda self: _('New'),
        readonly=True,
        copy=False
    )
    
    # Participants
    patient_id = fields.Many2one(
        'clinique.patient',
        string='Patient',
        required=True,
        ondelete='cascade'
    )
    
    medecin_id = fields.Many2one(
        'clinique.medecin',
        string='Médecin',
        required=True,
        ondelete='cascade'
    )
    
    # Planification
    date_heure = fields.Datetime(
        string='Date et heure',
        required=True,
        help="Date et heure du rendez-vous"
    )
    
    duree = fields.Integer(
        string='Durée (minutes)',
        default=30,
        required=True,
        help="Durée estimée du rendez-vous en minutes"
    )
    
    date_heure_fin = fields.Datetime(
        string='Heure de fin',
        compute='_compute_date_heure_fin',
        store=True
    )
    
    # Type et motif
    type_rendezvous = fields.Selection([
        ('consultation', 'Consultation'),
        ('controle', 'Contrôle'),
        ('urgence', 'Urgence'),
        ('vaccination', 'Vaccination'),
        ('suivi', 'Suivi médical'),
        ('bilan', 'Bilan de santé'),
        ('chirurgie', 'Intervention chirurgicale'),
        ('examen', 'Examen médical'),
        ('autre', 'Autre')
    ], string='Type de rendez-vous', required=True, default='consultation')
    
    motif = fields.Text(
        string='Motif du rendez-vous',
        required=True,
        help="Raison de la consultation"
    )
    
    # Priorité
    priorite = fields.Selection([
        ('faible', 'Faible'),
        ('normale', 'Normale'),
        ('elevee', 'Élevée'),
        ('urgente', 'Urgente')
    ], string='Priorité', default='normale', required=True)
    
    # Statut du rendez-vous
    state = fields.Selection([
        ('planifie', 'Planifié'),
        ('confirme', 'Confirmé'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé'),
        ('reporte', 'Reporté'),
        ('non_presente', 'Patient non présenté')
    ], string='Statut', default='planifie', required=True, tracking=True)
    
    # Informations de contact et confirmation
    telephone_confirmation = fields.Char(
        string='Téléphone confirmation',
        related='patient_id.telephone',
        readonly=True
    )
    
    confirme_par_patient = fields.Boolean(
        string='Confirmé par le patient',
        default=False
    )
    
    date_confirmation = fields.Datetime(
        string='Date de confirmation',
        readonly=True
    )
    
    rappel_envoye = fields.Boolean(
        string='Rappel envoyé',
        default=False,
        help="Indique si un rappel a été envoyé au patient"
    )
    
    # Notes et observations
    notes = fields.Text(string='Notes particulières')
    instructions_patient = fields.Text(
        string='Instructions pour le patient',
        help="Instructions à donner au patient avant le rendez-vous"
    )
    
    # Informations de création et modification
    date_creation = fields.Datetime(
        string='Date de création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    created_by = fields.Many2one(
        'res.users',
        string='Créé par',
        default=lambda self: self.env.user,
        readonly=True
    )
    
    # Lien vers la consultation
    consultation_id = fields.Many2one(
        'clinique.consultation',
        string='Consultation',
        readonly=True,
        help="Consultation créée suite à ce rendez-vous"
    )
    
    # Informations de report/annulation
    motif_annulation = fields.Text(string='Motif d\'annulation')
    date_annulation = fields.Datetime(string='Date d\'annulation', readonly=True)
    
    nouveau_rendezvous_id = fields.Many2one(
        'clinique.rendezvous',
        string='Nouveau rendez-vous',
        help="Nouveau rendez-vous en cas de report"
    )
    
    ancien_rendezvous_id = fields.Many2one(
        'clinique.rendezvous',
        string='Ancien rendez-vous',
        help="Ancien rendez-vous qui a été reporté"
    )
    
    # Champs de couleur pour le calendrier
    color = fields.Integer(
        string='Couleur',
        compute='_compute_color',
        store=True
    )
    
    @api.depends('date_heure', 'duree')
    def _compute_date_heure_fin(self):
        """Calcule l'heure de fin basée sur la durée"""
        for rdv in self:
            if rdv.date_heure and rdv.duree:
                rdv.date_heure_fin = rdv.date_heure + timedelta(minutes=rdv.duree)
            else:
                rdv.date_heure_fin = False
    
    @api.depends('state', 'priorite', 'type_rendezvous')
    def _compute_color(self):
        """Détermine la couleur pour l'affichage dans le calendrier"""
        color_map = {
            'planifie': 1,      # Bleu
            'confirme': 3,      # Vert
            'en_cours': 4,      # Jaune
            'termine': 2,       # Orange
            'annule': 6,        # Rouge
            'reporte': 5,       # Violet
            'non_presente': 8,  # Gris
        }
        
        # Couleurs spéciales pour priorité urgente
        for rdv in self:
            if rdv.priorite == 'urgente':
                rdv.color = 9  # Rouge vif
            else:
                rdv.color = color_map.get(rdv.state, 1)
    
    @api.model
    def create(self, vals):
        """Génère automatiquement la référence et effectue les validations"""
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('clinique.rendezvous') or _('New')
        
        return super(RendezVous, self).create(vals)
    
    def name_get(self):
        """Personnalise l'affichage du nom"""
        result = []
        for rdv in self:
            date_str = rdv.date_heure.strftime('%d/%m/%Y %H:%M') if rdv.date_heure else ''
            name = f"{rdv.patient_id.name} - {rdv.medecin_id.name} - {date_str}"
            result.append((rdv.id, name))
        return result
    
    def action_confirmer(self):
        """Confirme le rendez-vous"""
        for rdv in self:
            rdv.write({
                'state': 'confirme',
                'confirme_par_patient': True,
                'date_confirmation': fields.Datetime.now()
            })
        return True
    
    def action_commencer(self):
        """Marque le rendez-vous comme en cours"""
        for rdv in self:
            if rdv.state not in ['planifie', 'confirme']:
                raise ValidationError("Seuls les rendez-vous planifiés ou confirmés peuvent être commencés.")
            rdv.state = 'en_cours'
        return True
    
    def action_terminer(self):
        """Termine le rendez-vous et propose de créer une consultation"""
        for rdv in self:
            if rdv.state != 'en_cours':
                raise ValidationError("Seuls les rendez-vous en cours peuvent être terminés.")
            rdv.state = 'termine'
            
            # Option pour créer automatiquement une consultation
            if not rdv.consultation_id:
                consultation_vals = {
                    'patient_id': rdv.patient_id.id,
                    'medecin_id': rdv.medecin_id.id,
                    'date_consultation': rdv.date_heure,
                    'motif_consultation': rdv.motif,
                    'rendezvous_id': rdv.id,
                }
                consultation = self.env['clinique.consultation'].create(consultation_vals)
                rdv.consultation_id = consultation.id
        
        return True
    
    def action_annuler(self):
        """Annule le rendez-vous"""
        for rdv in self:
            if rdv.state in ['termine']:
                raise ValidationError("Un rendez-vous terminé ne peut pas être annulé.")
            rdv.write({
                'state': 'annule',
                'date_annulation': fields.Datetime.now()
            })
        return True
    
    def action_reporter(self):
        """Ouvre un assistant pour reporter le rendez-vous"""
        # Cette méthode ouvrira un assistant (wizard) pour choisir la nouvelle date
        return {
            'type': 'ir.actions.act_window',
            'name': 'Reporter le rendez-vous',
            'res_model': 'clinique.rendezvous.reporter.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_rendezvous_id': self.id}
        }
    
    def action_marquer_non_presente(self):
        """Marque le patient comme non présenté"""
        for rdv in self:
            if rdv.state not in ['planifie', 'confirme']:
                raise ValidationError("Seuls les rendez-vous planifiés ou confirmés peuvent être marqués comme non présentés.")
            rdv.state = 'non_presente'
        return True
    
    def action_envoyer_rappel(self):
        """Envoie un rappel au patient"""
        # Cette méthode sera implémentée pour envoyer des SMS/emails de rappel
        for rdv in self:
            # Logique d'envoi de rappel (SMS, email, etc.)
            rdv.rappel_envoye = True
        return True
    
    @api.constrains('date_heure', 'medecin_id', 'duree')
    def _check_disponibilite_medecin(self):
        """Vérifie la disponibilité du médecin pour le créneau demandé"""
        for rdv in self:
            if rdv.date_heure and rdv.medecin_id and rdv.duree:
                # Vérifier les horaires de travail du médecin
                if not rdv.medecin_id.est_disponible_creneau(rdv.date_heure, rdv.duree):
                    raise ValidationError(
                        f"Le Dr. {rdv.medecin_id.name} n'est pas disponible "
                        f"le {rdv.date_heure.strftime('%d/%m/%Y à %H:%M')}."
                    )
                
                # Vérifier les conflits avec d'autres rendez-vous
                conflits = self.search([
                    ('medecin_id', '=', rdv.medecin_id.id),
                    ('id', '!=', rdv.id),
                    ('state', 'not in', ['annule', 'non_presente']),
                    '|',
                    '&', ('date_heure', '<=', rdv.date_heure), ('date_heure_fin', '>', rdv.date_heure),
                    '&', ('date_heure', '<', rdv.date_heure_fin), ('date_heure_fin', '>=', rdv.date_heure_fin)
                ])
                
                if conflits:
                    raise ValidationError(
                        f"Le Dr. {rdv.medecin_id.name} a déjà un rendez-vous "
                        f"qui chevauche avec ce créneau."
                    )
    
    @api.constrains('date_heure')
    def _check_date_future(self):
        """Vérifie que la date du rendez-vous est dans le futur (sauf pour les urgences)"""
        for rdv in self:
            if rdv.date_heure and rdv.type_rendezvous != 'urgence':
                if rdv.date_heure <= datetime.now():
                    raise ValidationError(
                        "La date du rendez-vous doit être dans le futur "
                        "(sauf pour les urgences)."
                    )
    
    @api.constrains('duree')
    def _check_duree_positive(self):
        """Vérifie que la durée est positive"""
        for rdv in self:
            if rdv.duree <= 0:
                raise ValidationError("La durée du rendez-vous doit être positive.")
    
    def action_view_consultation(self):
        """Action pour afficher la consultation liée au rendez-vous"""
        if self.consultation_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Consultation',
                'res_model': 'clinique.consultation',
                'res_id': self.consultation_id.id,
                'view_mode': 'form',
                'target': 'current',
            }
        else:
            # Si pas de consultation, ouvrir l'action générale des consultations
            action = self.env.ref('gestion_clinique.action_consultations').read()[0]
            action['domain'] = [('rendezvous_id', '=', self.id)]
            action['context'] = {
                'default_rendezvous_id': self.id,
                'default_patient_id': self.patient_id.id,
                'default_medecin_id': self.medecin_id.id,
            }
            return action