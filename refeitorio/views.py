from django.urls import reverse_lazy
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView,
)
from django.db.models import Count, Q
from django.utils.dateparse import parse_date
from django.views.generic import TemplateView
from .models import Aluno, Turma, Refeicao
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from .forms import UsuarioCreateForm, UsuarioUpdateForm
from django.contrib import messages
from django.shortcuts import redirect



class HomeView(LoginRequiredMixin, TemplateView):
    template_name = 'refeitorio/home.html'

# ---------- TURMAS ----------

class TurmaListView(LoginRequiredMixin, ListView):
    model = Turma
    template_name = 'refeitorio/turma_lista.html'

class TurmaDetailView(LoginRequiredMixin, DetailView):
    model = Turma


class TurmaCreateView(LoginRequiredMixin, CreateView):
    model = Turma
    fields = ['turma', 'dia_semana', 'turno']
    template_name = 'refeitorio/form.html'
    success_url = reverse_lazy('refeitorio:turma_list')
    titulo = 'Nova turma'


class TurmaUpdateView(LoginRequiredMixin, UpdateView):
    model = Turma
    fields = ['turma', 'dia_semana', 'turno']
    template_name = 'refeitorio/form.html'
    success_url = reverse_lazy('refeitorio:turma_list')
    titulo = 'Editar turma'


class TurmaDeleteView(LoginRequiredMixin, DeleteView):
    model = Turma
    template_name = 'refeitorio/delete.html'
    success_url = reverse_lazy('refeitorio:turma_list')


# ---------- ALUNOS ----------
class AlunoListView(LoginRequiredMixin, ListView):
    model = Aluno
    template_name = 'refeitorio/aluno_lista.html'


class AlunoDetailView(LoginRequiredMixin, DetailView):
    model = Aluno


class AlunoCreateView(LoginRequiredMixin, CreateView):
    model = Aluno
    fields = ['nome_aluno', 'matricula', 'turma', 'situacao']
    template_name = 'refeitorio/form.html'
    success_url = reverse_lazy('refeitorio:aluno_list')
    titulo = 'Novo aluno'


class AlunoUpdateView(LoginRequiredMixin, UpdateView):
    model = Aluno
    fields = ['nome_aluno', 'matricula', 'turma', 'situacao']
    template_name = 'refeitorio/form.html'
    success_url = reverse_lazy('refeitorio:aluno_list')
    titulo = 'Editar aluno'


class AlunoDeleteView(LoginRequiredMixin, DeleteView):
    model = Aluno
    template_name = 'refeitorio/delete.html'
    success_url = reverse_lazy('refeitorio:aluno_list')

# ---------- REGISTRO ----------
class RefeicaoListView(LoginRequiredMixin, ListView):
    model = Refeicao
    template_name = 'refeitorio/refeicao_lista.html'


class RefeicaoCreateView(LoginRequiredMixin, CreateView):
    model = Refeicao
    fields = ['aluno', 'data']
    template_name = 'refeitorio/form.html'
    success_url = reverse_lazy('refeitorio:refeicao_list')
    titulo = 'Registrar refeição'

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['data'].widget.input_type = 'date'
        return form


class RefeicaoDeleteView(LoginRequiredMixin, DeleteView):
    model = Refeicao
    template_name = 'refeitorio/delete.html'
    success_url = reverse_lazy('refeitorio:refeicao_list')


# ---------- RELATÓRIO ----------
class RelatorioView(LoginRequiredMixin, TemplateView):
    template_name = 'refeitorio/relatorio.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        dias = [d[0] for d in Turma.DIAS_SEMANA]
        dia = self.request.GET.get('dia')
        data = parse_date(self.request.GET.get('data', ''))

        ctx['dias'] = dias
        ctx['dia'] = dia
        ctx['data'] = data

        if dia in dias:
            filtro_ref = Q(alunos__refeicoes__data=data) if data else Q()
            turmas = Turma.objects.filter(dia_semana=dia).annotate(
                esperados=Count('alunos', filter=Q(alunos__situacao=True), distinct=True),
                realizadas=Count('alunos__refeicoes', filter=filtro_ref, distinct=True),
            )
            ctx['turmas'] = turmas
            ctx['total_esperados'] = sum(t.esperados for t in turmas)
            ctx['total_realizadas'] = sum(t.realizadas for t in turmas)
        return ctx


# ---------- USUÁRIOS ----------
class UsuarioListView(LoginRequiredMixin, ListView):
    model = User
    template_name = 'refeitorio/usuario_lista.html'


class UsuarioCreateView(LoginRequiredMixin, CreateView):
    model = User
    form_class = UsuarioCreateForm
    template_name = 'refeitorio/form.html'
    success_url = reverse_lazy('refeitorio:usuario_list')
    titulo = 'Novo usuário'


class UsuarioUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UsuarioUpdateForm
    template_name = 'refeitorio/form.html'
    success_url = reverse_lazy('refeitorio:usuario_list')
    titulo = 'Editar usuário'


class UsuarioDeleteView(LoginRequiredMixin, DeleteView):
    model = User
    template_name = 'refeitorio/delete.html'
    success_url = reverse_lazy('refeitorio:usuario_list')

    def post(self, request, *args, **kwargs):
        if self.get_object() == request.user:
            messages.error(request, 'Você não pode excluir o seu próprio usuário.')
            return redirect('refeitorio:usuario_list')
        return super().post(request, *args, **kwargs)