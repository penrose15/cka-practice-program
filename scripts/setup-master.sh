#!/bin/bash
set -e

MASTER_IP=$(hostname -I | awk '{print $1}')
POD_CIDR="10.244.0.0/16"

echo "=== [1/4] kubeadm init (IP: $MASTER_IP) ==="
kubeadm init \
  --apiserver-advertise-address=$MASTER_IP \
  --pod-network-cidr=$POD_CIDR \
  --kubernetes-version=1.31.0

echo "=== [2/4] Setting up kubeconfig ==="
mkdir -p $HOME/.kube
cp /etc/kubernetes/admin.conf $HOME/.kube/config
chown $(id -u):$(id -g) $HOME/.kube/config

echo "=== [3/4] Installing Flannel CNI ==="
kubectl apply -f https://github.com/flannel-io/flannel/releases/latest/download/kube-flannel.yml

echo "=== [4/4] Generating join command ==="
echo "--------------------------------------"
echo "Run the following on the worker node:"
echo "--------------------------------------"
kubeadm token create --print-join-command
echo "--------------------------------------"
